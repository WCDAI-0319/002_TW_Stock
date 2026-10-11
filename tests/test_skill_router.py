"""Real native Git preparation; no receipt, hash or ownership exception."""
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import skill_router as router


class ConsumedControlCachePreparationTests(unittest.TestCase):
    cache='refs/remotes/origin/gpt-dispatch'

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)/'checkout'; self.root.mkdir()
        self.origin=Path(self.temp.name)/'origin.git'
        subprocess.run(['git','init','--bare',str(self.origin)],check=True,capture_output=True)
        self.git('init','--initial-branch=main')
        self.git('config','user.email','fixture@example.invalid')
        self.git('config','user.name','control cache fixture')
        (self.root/'file').write_text('base\n',encoding='utf8')
        self.git('add','file'); self.git('commit','-m','base')
        self.base=self.git('rev-parse','HEAD')
        (self.root/'file').write_text('control\n',encoding='utf8')
        self.git('add','file'); self.git('commit','-m','control')
        self.head=self.git('rev-parse','HEAD')
        self.git('remote','add','origin',str(self.origin))
        self.git('push','origin','HEAD:refs/heads/gpt-dispatch')
        self.git('update-ref','-d',self.cache)
        self.metadata={key:self.base for key in ('input_blob','dispatch_lock_commit',
            'dispatch_base_commit','bounded_repair_consumption_commit')}

    def git(self,*args):
        return subprocess.check_output(['git',*args],cwd=self.root,
            stderr=subprocess.PIPE).decode('utf8').strip()

    def absent(self):
        self.assertNotEqual(0,subprocess.run(['git','show-ref','--verify','--quiet',self.cache],
            cwd=self.root,capture_output=True).returncode)

    def test_missing_cache_recovers_exact_advertised_control_without_changing_head(self):
        original=self.git('rev-parse','HEAD')
        self.assertEqual(self.head,router._prepare_ci_dispatch_cache(self.root,self.metadata))
        self.assertEqual(self.head,self.git('rev-parse',self.cache))
        self.assertEqual(original,self.git('rev-parse','HEAD'))
        self.assertEqual('',self.git('status','--porcelain'))

    def test_existing_conflicting_cache_is_preserved(self):
        self.git('update-ref',self.cache,self.base)
        with self.assertRaisesRegex(router.RoutingError,'cache conflicts'):
            router._prepare_ci_dispatch_cache(self.root,self.metadata)
        self.assertEqual(self.base,self.git('rev-parse',self.cache))

    def test_existing_matching_cache_is_retained(self):
        self.git('update-ref',self.cache,self.head)
        self.assertIsNone(router._prepare_ci_dispatch_cache(self.root,self.metadata))
        self.assertEqual(self.head,self.git('rev-parse',self.cache))

    def test_no_consumption_does_not_prepare_or_fetch(self):
        with patch.object(router.subprocess,'run') as run:
            self.assertIsNone(router._prepare_ci_dispatch_cache(self.root,{}))
            run.assert_not_called()
        self.absent()

    def test_malformed_binding_fails_before_cache_preparation(self):
        for field in self.metadata:
            with self.subTest(field=field), self.assertRaisesRegex(router.RoutingError,'binding missing'):
                router._prepare_ci_dispatch_cache(self.root,{**self.metadata,field:'not-an-object'})
            self.absent()

    def test_symbolic_cache_is_rejected_and_preserved(self):
        self.git('symbolic-ref',self.cache,'refs/heads/main')
        with self.assertRaisesRegex(router.RoutingError,'symbolic'):
            router._prepare_ci_dispatch_cache(self.root,self.metadata)
        self.assertEqual('refs/heads/main',self.git('symbolic-ref',self.cache))

    def test_missing_remote_control_fails_closed(self):
        self.git('push','origin',':refs/heads/gpt-dispatch')
        with self.assertRaisesRegex(router.RoutingError,'head unavailable'):
            router._prepare_ci_dispatch_cache(self.root,self.metadata)
        self.absent()

    def test_remote_movement_does_not_create_cache(self):
        real=router.subprocess.check_output
        observations=iter([self.head,self.base])
        def moved(argv,**kwargs):
            if argv[:3]==['git','ls-remote','origin']:
                return (next(observations)+'\trefs/heads/gpt-dispatch\n').encode()
            return real(argv,**kwargs)
        with patch.object(router.subprocess,'check_output',side_effect=moved):
            with self.assertRaisesRegex(router.RoutingError,'head changed'):
                router._prepare_ci_dispatch_cache(self.root,self.metadata)
        self.absent()

    def test_concurrent_local_cache_is_not_overwritten(self):
        real=router.subprocess.run
        def concurrent(argv,**kwargs):
            if argv[:2]==['git','update-ref']:
                real(['git','update-ref',self.cache,self.base],cwd=self.root,
                    check=True,capture_output=True)
            return real(argv,**kwargs)
        with patch.object(router.subprocess,'run',side_effect=concurrent):
            with self.assertRaisesRegex(router.RoutingError,'preparation failed'):
                router._prepare_ci_dispatch_cache(self.root,self.metadata)
        self.assertEqual(self.base,self.git('rev-parse',self.cache))


if __name__=='__main__': unittest.main()
