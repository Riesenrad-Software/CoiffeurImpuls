# Third-Party Notices
This file records the approved runtime and build-time dependencies, their exact
versions and license identifiers as verified from the installed Python wheel metadata
and the committed package-lock.json for WP-01. No dependency may be added or upgraded
without Product Owner approval and security review.

## Python runtime dependencies (Python 3.13.5)
| Package | Version | License |
|---|---|---|
| asgiref | 3.14.0 | BSD-3-Clause |
| Django | 5.2.20 | BSD-3-Clause |
| django-axes | 9.1.1 | MIT |
| nh3 | 0.3.8 | MIT |
| pillow | 13.0.0 | MIT-CMU |
| sqlparse | 0.6.1 | BSD |

## Frontend build-time dependencies (Node.js 24.24.0 LTS, npm 11.21.3)
Not shipped as a production runtime. Generated CSS and Quill assets are committed.

| Package | Version | License | Notes |
|---|---|---|---|
| @jridgewell/gen-mapping | 0.3.13 | MIT |  |
| @jridgewell/remapping | 2.3.5 | MIT |  |
| @jridgewell/resolve-uri | 3.1.3 | MIT |  |
| @jridgewell/sourcemap-codec | 1.6.0 | MIT |  |
| @jridgewell/trace-mapping | 0.3.31 | MIT |  |
| @parcel/watcher | 2.6.0 | MIT |  |
| @parcel/watcher-android-arm64 | 2.6.0 | MIT | optional platform package |
| @parcel/watcher-darwin-arm64 | 2.6.0 | MIT | optional platform package |
| @parcel/watcher-darwin-x64 | 2.6.0 | MIT | optional platform package |
| @parcel/watcher-freebsd-x64 | 2.6.0 | MIT | optional platform package |
| @parcel/watcher-linux-arm-glibc | 2.6.0 | MIT | optional platform package |
| @parcel/watcher-linux-arm-musl | 2.6.0 | MIT | optional platform package |
| @parcel/watcher-linux-arm64-glibc | 2.6.0 | MIT | optional platform package |
| @parcel/watcher-linux-arm64-musl | 2.6.0 | MIT | optional platform package |
| @parcel/watcher-linux-x64-glibc | 2.6.0 | MIT | optional platform package |
| @parcel/watcher-linux-x64-musl | 2.6.0 | MIT | optional platform package |
| @parcel/watcher-win32-arm64 | 2.6.0 | MIT | optional platform package |
| @parcel/watcher-win32-x64 | 2.6.0 | MIT | optional platform package |
| @tailwindcss/cli | 4.3.5 | MIT |  |
| @tailwindcss/node | 4.3.5 | MIT |  |
| @tailwindcss/oxide | 4.3.5 | MIT |  |
| @tailwindcss/oxide-android-arm64 | 4.3.5 | MIT | optional platform package |
| @tailwindcss/oxide-darwin-arm64 | 4.3.5 | MIT | optional platform package |
| @tailwindcss/oxide-darwin-x64 | 4.3.5 | MIT | optional platform package |
| @tailwindcss/oxide-freebsd-x64 | 4.3.5 | MIT | optional platform package |
| @tailwindcss/oxide-linux-arm-gnueabihf | 4.3.5 | MIT | optional platform package |
| @tailwindcss/oxide-linux-arm64-gnu | 4.3.5 | MIT | optional platform package |
| @tailwindcss/oxide-linux-arm64-musl | 4.3.5 | MIT | optional platform package |
| @tailwindcss/oxide-linux-x64-gnu | 4.3.5 | MIT | optional platform package |
| @tailwindcss/oxide-linux-x64-musl | 4.3.5 | MIT | optional platform package |
| @tailwindcss/oxide-wasm32-wasi | 4.3.5 | MIT | optional platform package |
| @tailwindcss/oxide-wasm32-wasi/node_modules/@emnapi/core | 1.11.3 | MIT | optional platform package |
| @tailwindcss/oxide-wasm32-wasi/node_modules/@emnapi/runtime | 1.11.3 | MIT | optional platform package |
| @tailwindcss/oxide-wasm32-wasi/node_modules/@emnapi/wasi-threads | 1.2.3 | MIT | optional platform package |
| @tailwindcss/oxide-wasm32-wasi/node_modules/@napi-rs/wasm-runtime | 1.2.2 | MIT | optional platform package |
| @tailwindcss/oxide-wasm32-wasi/node_modules/@tybys/wasm-util | 0.10.3 | MIT | optional platform package |
| @tailwindcss/oxide-wasm32-wasi/node_modules/tslib | 2.8.1 | 0BSD | optional platform package |
| @tailwindcss/oxide-win32-arm64-msvc | 4.3.5 | MIT | optional platform package |
| @tailwindcss/oxide-win32-x64-msvc | 4.3.5 | MIT | optional platform package |
| detect-libc | 2.1.2 | Apache-2.0 |  |
| enhanced-resolve | 5.27.3 | MIT |  |
| eventemitter3 | 5.0.4 | MIT |  |
| fast-diff | 1.3.0 | Apache-2.0 |  |
| graceful-fs | 4.2.12 | BlueOak-1.0.0 |  |
| is-extglob | 2.1.1 | MIT |  |
| is-glob | 4.0.3 | MIT |  |
| jiti | 2.7.0 | MIT |  |
| lightningcss | 1.33.0 | MPL-2.0 |  |
| lightningcss-android-arm64 | 1.33.0 | MPL-2.0 | optional platform package |
| lightningcss-darwin-arm64 | 1.33.0 | MPL-2.0 | optional platform package |
| lightningcss-darwin-x64 | 1.33.0 | MPL-2.0 | optional platform package |
| lightningcss-freebsd-x64 | 1.33.0 | MPL-2.0 | optional platform package |
| lightningcss-linux-arm-gnueabihf | 1.33.0 | MPL-2.0 | optional platform package |
| lightningcss-linux-arm64-gnu | 1.33.0 | MPL-2.0 | optional platform package |
| lightningcss-linux-arm64-musl | 1.33.0 | MPL-2.0 | optional platform package |
| lightningcss-linux-x64-gnu | 1.33.0 | MPL-2.0 | optional platform package |
| lightningcss-linux-x64-musl | 1.33.0 | MPL-2.0 | optional platform package |
| lightningcss-win32-arm64-msvc | 1.33.0 | MPL-2.0 | optional platform package |
| lightningcss-win32-x64-msvc | 1.33.0 | MPL-2.0 | optional platform package |
| lodash-es | 4.18.1 | MIT |  |
| lodash.clonedeep | 4.5.0 | MIT |  |
| lodash.isequal | 4.5.0 | MIT |  |
| magic-string | 1.5.4 | MIT |  |
| mri | 1.2.0 | MIT |  |
| node-addon-api | 7.1.1 | MIT |  |
| parchment | 3.0.0 | BSD-3-Clause |  |
| picocolors | 1.1.1 | ISC |  |
| picomatch | 4.0.7 | MIT |  |
| quill | 2.0.3 | BSD-3-Clause |  |
| quill-delta | 5.1.0 | MIT |  |
| source-map-js | 1.3.0 | BSD-3-Clause |  |
| tailwindcss | 4.3.5 | MIT |  |
| tapable | 2.3.6 | MIT |  |

## License texts

- Quill 2.0.3 BSD-3-Clause license text is committed at `static/vendor/quill/LICENSE`;
  bundled third-party notices are in `static/vendor/quill/quill.js.LICENSE.txt`.
- Other packages retain their license texts in the approved wheelhouse metadata and
  npm package distributions.
