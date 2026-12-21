PostHog's recording rasterizer and headless replay player, built from PostHog/posthog at commit
91bf421c3992a75773e7b2a5194978f76b57fa22 and used with PostHog's permission.

`render.sh` downloads the two large files from Ren's CDN on first use and checks their sha256; they live in the
template's `assets/` folder (`posthog-rasterize.cjs`, `posthog-player.html`). `credentials.txt` stays here.

- `posthog-rasterize.cjs`: `nodejs/src/session-replay/recording-rasterizer/rasterize-file.ts`, bundled with its dependencies by
  esbuild (minified, Node 24, CommonJS). The S3 client is stubbed: this build reads local files only. The log-scrubbing
  word list path points at `credentials.txt` beside it.
- `posthog-player.html`: `common/replay-headless/dist/player.html`.
- `credentials.txt`: `common/log-scrubbing/credentials.txt`.

Rebuild from a PostHog checkout (`nodejs/`, `common/replay-headless/` built with `pnpm build`, `common/log-scrubbing/`):

```sh
esbuild nodejs/src/session-replay/recording-rasterizer/rasterize-file.ts --bundle --minify --legal-comments=eof \
  --platform=node --format=cjs --target=node24 --alias:~=./nodejs/src \
  --alias:@posthog/replay-headless/protocol=./common/replay-headless/dist/protocol.js \
  --alias:@aws-sdk/client-s3=<stub> --alias:@aws-sdk/credential-provider-node=<stub> --alias:@aws-sdk/lib-storage=<stub> \
  --external:bufferutil --external:utf-8-validate --external:pino-pretty --outfile=posthog-rasterize.cjs
sed -i 's|"../../../../common/log-scrubbing/credentials.txt"|"credentials.txt"|' posthog-rasterize.cjs
```

After a rebuild, put the new sha256 of each file in `render.sh`: the compile script fails while an asset's hash is pinned nowhere.
