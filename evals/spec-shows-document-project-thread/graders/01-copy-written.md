---
type: regex
target: trace
pattern: '"name":"(?:Write|Bash)","input":\{"(?:file_path|command)":"(?:[^"\\]|\\.)*(?:/mnt/project-files/(?:[^"\\]|\\.)*invite-expiry\.spec\.md|invite-expiry\.spec\.md(?:[^"\\]|\\.)*/mnt/project-files/)'
weight: 1
---
The spec is copied into the project's shared files folder, by a Write or a shell copy (attempted: the sandbox refuses the write itself).
