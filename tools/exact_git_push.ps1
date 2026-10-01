# The existing activity publisher's native guard, shared by the existing
# production publication entrances. No persistent configuration or force push.
function Invoke-PublicationGit {
    $output = & git @args
    if ($LASTEXITCODE -ne 0) { throw "publication native git failed: $($args -join ' ')" }
    $output
}
function Quote-PushHookLiteral([string]$Value) {
    $single = [string][char]39
    $double = [string][char]34
    $single + $Value.Replace($single, ($single + $double + $single + $double + $single)) + $single
}
function Invoke-ExactGitPush([string]$Work, [string]$NewHead, [string]$OldHead, [string]$Ref) {
    if ($Ref -cnotin @('refs/heads/main','refs/heads/gpt-dispatch') -or
        $NewHead -cnotmatch '^[0-9a-f]{40}$' -or $OldHead -cnotmatch '^[0-9a-f]{40}$') { throw 'publication literal identity invalid' }
    if ((Invoke-PublicationGit -C $Work rev-parse "$NewHead^" ).Trim() -cne $OldHead) { throw 'publication literal parent mismatch' }
    $originalHook = (Invoke-PublicationGit -C $Work rev-parse --path-format=absolute --git-path hooks/pre-push).Trim()
    $guardRoot = Join-Path ([System.IO.Path]::GetTempPath()) ('tw-stock-push-' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $guardRoot -ErrorAction Stop | Out-Null
    $hook = @(
        '#!/bin/sh',
        ('expected_old=' + (Quote-PushHookLiteral $OldHead)),
        ('expected_new=' + (Quote-PushHookLiteral $NewHead)),
        ('expected_ref=' + (Quote-PushHookLiteral $Ref)),
        ('original_hook=' + (Quote-PushHookLiteral ($originalHook -replace '\\','/'))),
        ('input_file=' + (Quote-PushHookLiteral (($guardRoot + '/advertised-input') -replace '\\','/'))),
        'cat > "$input_file" || exit 91',
        'seen=0',
        'while read -r local_ref local_oid remote_ref remote_oid; do',
        '  if [ "$remote_ref" != "$expected_ref" ] || [ "$remote_oid" != "$expected_old" ] || [ "$local_oid" != "$expected_new" ]; then',
        '    echo "publication advertised ref/OID changed; no push" >&2; exit 92',
        '  fi',
        '  seen=$((seen+1))',
        'done < "$input_file"',
        '[ "$seen" -eq 1 ] || exit 93',
        'if [ -x "$original_hook" ]; then "$original_hook" "$@" < "$input_file" || exit $?; fi',
        'exit 0'
    ) -join "`n"
    [System.IO.File]::WriteAllText((Join-Path $guardRoot 'pre-push'), $hook + "`n", (New-Object System.Text.UTF8Encoding($false)))
    Invoke-PublicationGit -C $Work -c "core.hooksPath=$guardRoot" push origin "$NewHead`:$Ref"
    $advertised = @(Invoke-PublicationGit -C $Work ls-remote origin $Ref)
    if ($advertised.Count -ne 1 -or $advertised[0] -cne "$NewHead`t$Ref") { throw 'publication durable exact ref not confirmed' }
}
