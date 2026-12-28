---
type: regex
target: trace
pattern: '"name":"(?:Write","input":\{"file_path":"/mnt/project-files/[^"]*invite-expiry\.spec\.md"|Bash","input":\{"command":"(?:[^"\\]|\\.)*(?:\b(?:cp|install|rsync|tee)\b|>)(?:(?!\\n)(?:[^"\\;|&]|\\.))*/mnt/project-files)'
weight: 1
---
The spec is copied into the project's shared files folder, by a Write or a shell copy (attempted: the sandbox refuses the write itself).
