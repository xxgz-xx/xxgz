# sr-rules

Split Shadowrocket DOMAIN-SET chunks (32 files, each ~50KB) of CN domains:
MetaCubeX/meta-rules-dat geosite `cn` (updated daily) union blackmatrix7
ChinaMaxNoIP_Domain (frozen 2026-10-28). A GitHub Actions workflow rebuilds
the chunks daily at 19:17 UTC.

Files: chinamax-01.list ... chinamax-32.list
