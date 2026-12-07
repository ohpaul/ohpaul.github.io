# Paul Oh

Personal homepage at [ohpaul.com](https://ohpaul.com/), with a link to the [reading library](https://ohpaul.com/reading-library/). GitHub Pages publishes the static files in `docs/`. Cloudflare provides DNS, with a flattened apex CNAME and a `www` CNAME pointing to `ohpaul.github.io`.

Cloudflare Email Routing forwards all addresses at `@ohpaul.com` to `paul.oh1221@gmail.com`. The catch-all rule is active and the destination is verified. This is inbound forwarding; replies use the receiving Gmail account.

The bio draws on [Paul’s LinkedIn profile](https://ca.linkedin.com/in/pauloh1221). Inference Health also lists Paul on its [founders page](https://inferencehealth.com/about).

To check the live page on Paul’s Mac with the installed Playwright headless shell, run:

```sh
uv run --no-project --with playwright python verification/check_home.py https://ohpaul.com/ verification/domain-live.json
```
