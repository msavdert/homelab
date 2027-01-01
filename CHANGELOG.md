# Changelog

## [0.28.2](https://github.com/msavdert/homelab/compare/v0.28.1...v0.28.2) (2027-01-01)


### Documentation

* the archive folders before the current generations are deleted ([#199](https://github.com/msavdert/homelab/issues/199)) ([a1795c4](https://github.com/msavdert/homelab/commit/a1795c4c9d65c3c444f0ced92f5259366bf71f94))

## [0.28.1](https://github.com/msavdert/homelab/compare/v0.28.0...v0.28.1) (2027-01-01)


### Bug fixes

* **flux:** turn off the web interface of the Flux Operator ([#195](https://github.com/msavdert/homelab/issues/195)) ([d3e5e85](https://github.com/msavdert/homelab/commit/d3e5e85446bc6e71a02649568726575b4e028fa7))


### Documentation

* add capacity, inventory and glossary pages ([#193](https://github.com/msavdert/homelab/issues/193)) ([8da73f6](https://github.com/msavdert/homelab/commit/8da73f6a7b7a1cf2367deb0e12db8e3848fa22c0))
* draw three flows and index the decisions by topic ([#191](https://github.com/msavdert/homelab/issues/191)) ([22f4340](https://github.com/msavdert/homelab/commit/22f4340530d3c661edf49d631bc5016ec1e5f1c2))
* explain the port that stayed, bring the handoff up to date ([#196](https://github.com/msavdert/homelab/issues/196)) ([65f632d](https://github.com/msavdert/homelab/commit/65f632d056bb8a5f4f33889a26f9708386e859c9))
* move the plans of closed phases out of the roadmap ([#190](https://github.com/msavdert/homelab/issues/190)) ([bc003d6](https://github.com/msavdert/homelab/commit/bc003d6269ab56764c924bf12cf7e35c69084e4c))
* record the plan for a public service (D75) ([#194](https://github.com/msavdert/homelab/issues/194)) ([d821632](https://github.com/msavdert/homelab/commit/d821632588b0696a5d16ae5e428c2c8205d54b92))

## [0.28.0](https://github.com/msavdert/homelab/compare/v0.27.0...v0.28.0) (2026-12-31)


### Features

* **observability:** update victoria-metrics-k8s-stack to 0.102.0 ([#186](https://github.com/msavdert/homelab/issues/186)) ([ba93879](https://github.com/msavdert/homelab/commit/ba93879a864617f44d28e726d43c43d56062daf4))


### Documentation

* bring the handoff up to date after the updates of 2026-12-31 ([#188](https://github.com/msavdert/homelab/issues/188)) ([a09aa8d](https://github.com/msavdert/homelab/commit/a09aa8d6ecd2356c2541219437cb476a2adf23af))
* bring the log versions and the handoff up to date ([#183](https://github.com/msavdert/homelab/issues/183)) ([2113f8a](https://github.com/msavdert/homelab/commit/2113f8a7f4fc83823829a03568357da8c69fa6fc))

## [0.27.0](https://github.com/msavdert/homelab/compare/v0.26.0...v0.27.0) (2026-12-28)


### Features

* drill a network cut, synchronous replication and a dead node ([#171](https://github.com/msavdert/homelab/issues/171)) ([ab04cd8](https://github.com/msavdert/homelab/commit/ab04cd8386f4363123e38a2cdd293255b0fcea9e))
* make postgres replicate synchronously ([#180](https://github.com/msavdert/homelab/issues/180)) ([5c0dff3](https://github.com/msavdert/homelab/commit/5c0dff3ea719113631d9fddfd83464cec16838e7))
* run the CloudNativePG operator and its backup plugin twice ([#179](https://github.com/msavdert/homelab/issues/179)) ([0b00bc1](https://github.com/msavdert/homelab/commit/0b00bc1a5ecba0806e81b15b54d1531e31645fb6))


### Documentation

* add the task page for replacing a node ([#172](https://github.com/msavdert/homelab/issues/172)) ([e141d25](https://github.com/msavdert/homelab/commit/e141d25b0094f978673cd4e626025bb54e58b8c6))
* close phase 23 with the guide on losing a node ([#181](https://github.com/msavdert/homelab/issues/181)) ([57fe0dd](https://github.com/msavdert/homelab/commit/57fe0dd7180bcb7f1cb57df2035b331b8f87e10d))
* open phase 23, losing a node ([#169](https://github.com/msavdert/homelab/issues/169)) ([3dadd1a](https://github.com/msavdert/homelab/commit/3dadd1a931c005b45462557be01bb211e9a74c7b))

## [0.26.0](https://github.com/msavdert/homelab/compare/v0.25.0...v0.26.0) (2026-12-27)


### Features

* deny pods the ports of the host on every address ([#162](https://github.com/msavdert/homelab/issues/162)) ([7b75a04](https://github.com/msavdert/homelab/commit/7b75a04e5b7179b51d9d91de717d8ea190557604))
* deny pods the private network of the host and the tailnet ([#161](https://github.com/msavdert/homelab/issues/161)) ([6e42b48](https://github.com/msavdert/homelab/commit/6e42b489c57c47d572cc8e20221ae86ff4fd731c))
* limit the secret store to the namespaces that use it ([#165](https://github.com/msavdert/homelab/issues/165)) ([50eeda3](https://github.com/msavdert/homelab/commit/50eeda309c3ecbec4224be62d046e14160156b9a))
* lock a Keycloak user after ten wrong passwords ([#166](https://github.com/msavdert/homelab/issues/166)) ([f869175](https://github.com/msavdert/homelab/commit/f86917591582b790bc18161a28cb0604fd27e5fa))
* pin every chart by digest, also in the bootstrap tasks ([#164](https://github.com/msavdert/homelab/issues/164)) ([af40ff8](https://github.com/msavdert/homelab/commit/af40ff892e2179d23c5c257fc6b8120a0366aad9))
* pin the dashboards chart by digest ([#163](https://github.com/msavdert/homelab/issues/163)) ([8b6e219](https://github.com/msavdert/homelab/commit/8b6e219c63421e17d788cbdd32f4ba819f01e0fe))


### Documentation

* close phase 22, cluster limits guide ([#167](https://github.com/msavdert/homelab/issues/167)) ([5cc55e0](https://github.com/msavdert/homelab/commit/5cc55e0d29582e7e5ad0cc61ae327151b652067e))
* open phase 22, limits inside the cluster ([#159](https://github.com/msavdert/homelab/issues/159)) ([94ccdd8](https://github.com/msavdert/homelab/commit/94ccdd8fb303c43bcb9f69769fc574318f0fd0d3))

## [0.25.0](https://github.com/msavdert/homelab/compare/v0.24.0...v0.25.0) (2026-12-26)


### Features

* stop databases without waiting for sessions, and keep query statistics ([#157](https://github.com/msavdert/homelab/issues/157)) ([cbf7415](https://github.com/msavdert/homelab/commit/cbf7415c7947f3e1b613197fb4c8f31869a14e93))

## [0.24.0](https://github.com/msavdert/homelab/compare/v0.23.0...v0.24.0) (2026-12-26)


### Features

* add the failure drill cluster and its measuring tools ([#155](https://github.com/msavdert/homelab/issues/155)) ([1392747](https://github.com/msavdert/homelab/commit/1392747758741bda2cb33dec23643f32775a8fb1))


### Documentation

* close phase 21, losing a primary and losing data ([#156](https://github.com/msavdert/homelab/issues/156)) ([949108d](https://github.com/msavdert/homelab/commit/949108d9c9b1dac7359bc5aa7c50b6400b8bbfc6))
* open phase 21, losing a primary and losing data ([#153](https://github.com/msavdert/homelab/issues/153)) ([734fceb](https://github.com/msavdert/homelab/commit/734fceb12ef2f8e38f78ab351faa56dadc469e34))

## [0.23.0](https://github.com/msavdert/homelab/compare/v0.22.0...v0.23.0) (2026-12-26)


### Features

* give agents read-only cluster credentials ([#151](https://github.com/msavdert/homelab/issues/151)) ([b0449f1](https://github.com/msavdert/homelab/commit/b0449f16aac4462ae084f66d874b8f0349968659))
* refuse live commands in subagents and unaudited merges ([#150](https://github.com/msavdert/homelab/issues/150)) ([df7499b](https://github.com/msavdert/homelab/commit/df7499b4f92bad080dad3310ab348a771a9a26b8))


### Documentation

* close phase 20, agent limits ([#152](https://github.com/msavdert/homelab/issues/152)) ([6ff5467](https://github.com/msavdert/homelab/commit/6ff5467e24c9845be7690c70259c76f00d7ff17e))
* open phase 20, agent limits ([#148](https://github.com/msavdert/homelab/issues/148)) ([a446632](https://github.com/msavdert/homelab/commit/a44663245cb4998209dffe2b0e65b71ad215df42))

## [0.22.0](https://github.com/msavdert/homelab/compare/v0.21.2...v0.22.0) (2026-12-25)


### Features

* **kubernetes:** link the lab's alerts to their page ([#145](https://github.com/msavdert/homelab/issues/145)) ([ba7081f](https://github.com/msavdert/homelab/commit/ba7081f54215630b73db8f60f770eb04755b63bf))


### Documentation

* add a page for adding an application ([#146](https://github.com/msavdert/homelab/issues/146)) ([39f6874](https://github.com/msavdert/homelab/commit/39f6874f4315492f156beabcc4257253cc77ae6a))
* add a page for rebuilding the cluster ([#142](https://github.com/msavdert/homelab/issues/142)) ([bc82874](https://github.com/msavdert/homelab/commit/bc82874ff75077751925bbe61e02536faa6f8b2d))
* add a page for restoring a database ([#139](https://github.com/msavdert/homelab/issues/139)) ([e4296ad](https://github.com/msavdert/homelab/commit/e4296adf883b1653a068fc09d0e9398905814e04))
* add a page for what to do when an alert arrives ([#143](https://github.com/msavdert/homelab/issues/143)) ([e74a3da](https://github.com/msavdert/homelab/commit/e74a3da4d7e155098c3705e3f3f985d99cf6d6ff))
* add a quick reference ([#147](https://github.com/msavdert/homelab/issues/147)) ([1658234](https://github.com/msavdert/homelab/commit/1658234c1a43f393f0cb8419c0adda3356096189))
* record the first restore of keycloak-db ([#141](https://github.com/msavdert/homelab/issues/141)) ([3d10eb6](https://github.com/msavdert/homelab/commit/3d10eb64be5759d8a18a0c79ccf60caa8d0578ab))

## [0.21.2](https://github.com/msavdert/homelab/compare/v0.21.1...v0.21.2) (2026-12-25)


### Documentation

* bring the working rules in line with practice ([#136](https://github.com/msavdert/homelab/issues/136)) ([902327c](https://github.com/msavdert/homelab/commit/902327c98dd924b58bbe5f48dda07df411beba29))
* start page by task, short handoff outside the site ([#138](https://github.com/msavdert/homelab/issues/138)) ([308dffc](https://github.com/msavdert/homelab/commit/308dffc6f78b93c128be42fcf900dce679daa7a0))

## [0.21.1](https://github.com/msavdert/homelab/compare/v0.21.0...v0.21.1) (2026-12-25)


### Bug fixes

* **kubernetes:** protect volumes, retry failed releases, narrow Secret access ([#133](https://github.com/msavdert/homelab/issues/133)) ([eeea28a](https://github.com/msavdert/homelab/commit/eeea28a1f0394d6a206fcdb6740afda791b58f35))

## [0.21.0](https://github.com/msavdert/homelab/compare/v0.20.0...v0.21.0) (2026-12-25)


### Features

* **infra:** give the lab nodes a higher CPU weight ([#127](https://github.com/msavdert/homelab/issues/127)) ([6c5b0f0](https://github.com/msavdert/homelab/commit/6c5b0f0c1e6feca74d82f2a2aa2f86f5f383ceb3))
* **observability:** alert when Flux, secrets or certificates stop ([#131](https://github.com/msavdert/homelab/issues/131)) ([644a9ec](https://github.com/msavdert/homelab/commit/644a9ecf0c0f6211176d637239badac39a09c01f))


### Bug fixes

* **kubernetes:** make a rebuild from Git possible again ([#129](https://github.com/msavdert/homelab/issues/129)) ([7e5d7af](https://github.com/msavdert/homelab/commit/7e5d7af0346756fbf39698ab966f7a57bfbae3aa))


### Documentation

* add the monthly maintenance round ([#130](https://github.com/msavdert/homelab/issues/130)) ([e51d25f](https://github.com/msavdert/homelab/commit/e51d25f3f8e058ffe26cfb3c9c0293771b9e729e))
* close phase 19, platform alerts ([#132](https://github.com/msavdert/homelab/issues/132)) ([d21fdfe](https://github.com/msavdert/homelab/commit/d21fdfe67cb6556dba91022f2fd00989541b7f77))

## [0.20.0](https://github.com/msavdert/homelab/compare/v0.19.0...v0.20.0) (2026-12-25)


### Features

* **database:** upgrade cluster postgres to PostgreSQL 19 ([#125](https://github.com/msavdert/homelab/issues/125)) ([3dcbfef](https://github.com/msavdert/homelab/commit/3dcbfefa9bd23619b126b19c6afc1a19a23127d9))


### Documentation

* close phase 18, PostgreSQL 19 ([#126](https://github.com/msavdert/homelab/issues/126)) ([69b053a](https://github.com/msavdert/homelab/commit/69b053a166bb5f1beb01872f0f8a5e04cf513aa1))
* record the maintenance of 2026-12-24 ([#123](https://github.com/msavdert/homelab/issues/123)) ([165e7f9](https://github.com/msavdert/homelab/commit/165e7f939c44bca26bdd6cc9ae81d6535d3d9711))

## [0.19.0](https://github.com/msavdert/homelab/compare/v0.18.0...v0.19.0) (2026-12-23)


### Features

* **external-secrets:** update External Secrets to 3.0.0 ([#114](https://github.com/msavdert/homelab/issues/114)) ([f154497](https://github.com/msavdert/homelab/commit/f154497b91bddfe4abdd1984053c46c5b17b2a0c))
* **observability:** update victoria-metrics-k8s-stack to 0.101.0 ([#115](https://github.com/msavdert/homelab/issues/115)) ([d93a3dc](https://github.com/msavdert/homelab/commit/d93a3dcabe9187b3a79151a31688d9880b6690df))

## [0.18.0](https://github.com/msavdert/homelab/compare/v0.17.0...v0.18.0) (2026-12-23)


### Features

* **cnpg-system:** update CloudNativePG to 1.31.0 ([#111](https://github.com/msavdert/homelab/issues/111)) ([1dc3aa4](https://github.com/msavdert/homelab/commit/1dc3aa4c7e908981c99af504a5f11617d9144572))


### Documentation

* add the CloudNativePG upgrade guide ([#113](https://github.com/msavdert/homelab/issues/113)) ([e93a19c](https://github.com/msavdert/homelab/commit/e93a19c8f5c693c0c884080b81aeaaaa7094e1b4))

## [0.17.0](https://github.com/msavdert/homelab/compare/v0.16.1...v0.17.0) (2026-12-22)


### Features

* **talos:** delete unused images from 70 percent disk use ([#109](https://github.com/msavdert/homelab/issues/109)) ([e0d9690](https://github.com/msavdert/homelab/commit/e0d96909aa8064ef15bbe00ddf953f7c56be9a5f))


### Documentation

* add upgrade guides for PostgreSQL, Talos and Kubernetes ([#107](https://github.com/msavdert/homelab/issues/107)) ([5670852](https://github.com/msavdert/homelab/commit/5670852550dde4cb7bd342245911294b2e61f9f6))
* record the first image cleanup ([#110](https://github.com/msavdert/homelab/issues/110)) ([4bb1aaa](https://github.com/msavdert/homelab/commit/4bb1aaa831ec370c6a0fa2d25d8b0e2d7a9daec7))

## [0.16.1](https://github.com/msavdert/homelab/compare/v0.16.0...v0.16.1) (2026-12-22)


### Bug fixes

* **keycloak:** update operator and server to 26.8.4 ([#99](https://github.com/msavdert/homelab/issues/99)) ([b7cddf2](https://github.com/msavdert/homelab/commit/b7cddf2a06764a3f8e435f5b356b8bb6940df4ad))
* let Renovate raise updates without a release date ([#90](https://github.com/msavdert/homelab/issues/90)) ([c05d8f9](https://github.com/msavdert/homelab/commit/c05d8f9191b4d801c55e41447eabb7091e34a458))


### Documentation

* record the maintenance of 2026-12-22 ([#102](https://github.com/msavdert/homelab/issues/102)) ([06f4cd5](https://github.com/msavdert/homelab/commit/06f4cd566a114b3454e977f7f99ffef06c0595fd))

## [0.16.0](https://github.com/msavdert/homelab/compare/v0.15.0...v0.16.0) (2026-12-21)


### Features

* **database:** add obenhub reader namespace and monitoring role ([#87](https://github.com/msavdert/homelab/issues/87)) ([be6d9a6](https://github.com/msavdert/homelab/commit/be6d9a6011a63c716a29f34a5f88f1996a0b486b))


### Bug fixes

* **storage:** give pods with a local volume scheduling priority ([#89](https://github.com/msavdert/homelab/issues/89)) ([5f39f21](https://github.com/msavdert/homelab/commit/5f39f213bbab0717ab083dde5f3eed981dfe1452))


### Documentation

* bring guides and entry pages up to date after phase 16 ([#85](https://github.com/msavdert/homelab/issues/85)) ([0c83a51](https://github.com/msavdert/homelab/commit/0c83a51631e71b2e9704dd0903c506cceaf1f7f8))
* close phase 17 obenhub reader ([#88](https://github.com/msavdert/homelab/issues/88)) ([a70663d](https://github.com/msavdert/homelab/commit/a70663d9a04deec05cc45c3a4c1f9ef0319e97a3))

## [0.15.0](https://github.com/msavdert/homelab/compare/v0.14.0...v0.15.0) (2026-12-04)


### Features

* **observability:** scrape etcd, scheduler and controller manager (phase 16) ([#80](https://github.com/msavdert/homelab/issues/80)) ([8c3036a](https://github.com/msavdert/homelab/commit/8c3036ab7fc388eb552b213925d14026aa138da4))


### Bug fixes

* **observability:** drop the scheduler's latency recordings (phase 16) ([#83](https://github.com/msavdert/homelab/issues/83)) ([a6d1e0e](https://github.com/msavdert/homelab/commit/a6d1e0e6aa337da3688493d8814d8b619b0519a2))


### Documentation

* close phase 16, control plane metrics ([#84](https://github.com/msavdert/homelab/issues/84)) ([1c92c04](https://github.com/msavdert/homelab/commit/1c92c04e4344c6b997fefdacd2fc3f2edd5c03e5))
* record the OpenTofu state key of its own and bucket versioning (D54) ([#82](https://github.com/msavdert/homelab/issues/82)) ([423950b](https://github.com/msavdert/homelab/commit/423950b9fd09638f6628481038f3e2dacdb74bac))

## [0.14.0](https://github.com/msavdert/homelab/compare/v0.13.0...v0.14.0) (2026-12-04)


### Features

* **observability:** VictoriaLogs and its collector (phase 15) ([#76](https://github.com/msavdert/homelab/issues/76)) ([6ea9f25](https://github.com/msavdert/homelab/commit/6ea9f251d3f637e5ec0e1eeab0951fc3a3d14da0))


### Bug fixes

* **observability:** PostgreSQL text as the log message ([#78](https://github.com/msavdert/homelab/issues/78)) ([97d973d](https://github.com/msavdert/homelab/commit/97d973d2f4dbd5c9f025f952ccb2b1c4d84b4196))


### Documentation

* close phase 15, logs ([#79](https://github.com/msavdert/homelab/issues/79)) ([1cb27c0](https://github.com/msavdert/homelab/commit/1cb27c0bd21d7ea85604e0124ba54249043745d6))

## [0.13.0](https://github.com/msavdert/homelab/compare/v0.12.0...v0.13.0) (2026-12-03)


### Features

* **observability:** Alertmanager with the Watchdog dead man (phase 12) ([#64](https://github.com/msavdert/homelab/issues/64)) ([d0abb01](https://github.com/msavdert/homelab/commit/d0abb01e95e32c610ab97f9ac89839c42de723c0))
* **observability:** backup and database alerts (phase 13) ([#73](https://github.com/msavdert/homelab/issues/73)) ([232071d](https://github.com/msavdert/homelab/commit/232071dadad8bdebd9064dd9c11b63ce2a26757b))
* **observability:** Telegram receiver for Alertmanager (phase 12) ([#66](https://github.com/msavdert/homelab/issues/66)) ([2f8aaec](https://github.com/msavdert/homelab/commit/2f8aaecce8f1d268ac533ebbaeca90b58969aee2))


### Bug fixes

* **database:** take every backup on the primary (D48) ([#67](https://github.com/msavdert/homelab/issues/67)) ([030f989](https://github.com/msavdert/homelab/commit/030f989e1f7bf36069803f8309bb0138e259a76b))
* **observability:** raise vmagent's CPU limit to 1 ([#71](https://github.com/msavdert/homelab/issues/71)) ([d423126](https://github.com/msavdert/homelab/commit/d4231261515d54c7dbaa226745b33d67a320f4d4))
* **observability:** vmalert external URL points at Grafana ([#68](https://github.com/msavdert/homelab/issues/68)) ([63386c5](https://github.com/msavdert/homelab/commit/63386c555fefa993c3d70e14075f759585450112))
* **secrets:** refresh ExternalSecrets once a day (D49) ([#70](https://github.com/msavdert/homelab/issues/70)) ([a6a57de](https://github.com/msavdert/homelab/commit/a6a57dea42758d458e7296e4994ca3c8f91148c0))


### Documentation

* close phase 12, alert delivery and dead man's switch ([#72](https://github.com/msavdert/homelab/issues/72)) ([fcfbe7d](https://github.com/msavdert/homelab/commit/fcfbe7d0e40dbb962d2a5dc17802cc032afbe6a0))
* close phase 13, backup and database alerts ([#75](https://github.com/msavdert/homelab/issues/75)) ([e541584](https://github.com/msavdert/homelab/commit/e5415844726494736638b70021142b978c16700c))
* **database:** close phase 7 follow-up 6b, retention back to 7d ([#69](https://github.com/msavdert/homelab/issues/69)) ([ec65873](https://github.com/msavdert/homelab/commit/ec6587369ac641b26a33e26ae19b11b6a0b5d439))
* **decisions:** record D47, alert delivery for phase 12 ([#63](https://github.com/msavdert/homelab/issues/63)) ([8a8c4b2](https://github.com/msavdert/homelab/commit/8a8c4b289e04e7528f91d8409d41e39b77fff89e))
* **handoff:** phase 12 progress, gates 1, 4 and 7 passed ([#65](https://github.com/msavdert/homelab/issues/65)) ([4a302a6](https://github.com/msavdert/homelab/commit/4a302a6096238b027df8b60e1f2568204a80288f))
* **handoff:** phase 13 progress, gates 1-4 and 6 passed ([#74](https://github.com/msavdert/homelab/issues/74)) ([c1b0458](https://github.com/msavdert/homelab/commit/c1b0458c88b5c3c10a8531ce1b0151884ab928ea))
* open phase 12, alert delivery and dead man's switch ([#62](https://github.com/msavdert/homelab/issues/62)) ([d502cef](https://github.com/msavdert/homelab/commit/d502cef81924cf80ed0d588a809afafe4abcb543))
* plan monitoring phases 12 to 16 and record D46 ([#58](https://github.com/msavdert/homelab/issues/58)) ([451bb76](https://github.com/msavdert/homelab/commit/451bb765b07b2e5fe0fc6aac069a064d11e3bde4))
* **roadmap:** phase 12 reuses the owner's healthchecks.io account ([#60](https://github.com/msavdert/homelab/issues/60)) ([58b94da](https://github.com/msavdert/homelab/commit/58b94da88457a3bec48656dbc8230b2ddb151bf7))
* **roadmap:** phase 12 uses a Telegram bot of the lab's own ([#61](https://github.com/msavdert/homelab/issues/61)) ([ce271f6](https://github.com/msavdert/homelab/commit/ce271f64f45333607da87b516d380b9f4070e367))

## [0.12.0](https://github.com/msavdert/homelab/compare/v0.11.0...v0.12.0) (2026-11-17)


### Features

* **database:** recover both clusters from their archives on rebuild (D45) ([#56](https://github.com/msavdert/homelab/issues/56)) ([844289c](https://github.com/msavdert/homelab/commit/844289cad491e7b38825ed08bcc8219c059c0ce9))
* **talos:** add talos:upgrade-k8s; bootstrap:flux ends when the bootstrap releases are adopted ([#55](https://github.com/msavdert/homelab/issues/55)) ([16944f8](https://github.com/msavdert/homelab/commit/16944f8270854e44c242ce7e113b1fbeedd5b902))


### Bug fixes

* **database:** resources for both PostgreSQL clusters and their sidecars ([#53](https://github.com/msavdert/homelab/issues/53)) ([57dec49](https://github.com/msavdert/homelab/commit/57dec499f859dea9d1a06fe41a1d8820b9173b89))


### Documentation

* add the between-phases rule and align agent command lists ([#49](https://github.com/msavdert/homelab/issues/49)) ([6b1658f](https://github.com/msavdert/homelab/commit/6b1658f4665d2fa231faef2456876766426f30fb))
* bring entry documents, architecture and comments up to phase 10 ([#52](https://github.com/msavdert/homelab/issues/52)) ([99161b5](https://github.com/msavdert/homelab/commit/99161b5a55a73596adcc31afee34fa15d6866d2c))
* close phase 11, Rebuild guide ([#57](https://github.com/msavdert/homelab/issues/57)) ([e3559c9](https://github.com/msavdert/homelab/commit/e3559c9efce4726da5beda466d384ca5eef9d9e7))
* open phase 11, rebuild and restore drill (D45) ([#54](https://github.com/msavdert/homelab/issues/54)) ([8efa4f8](https://github.com/msavdert/homelab/commit/8efa4f83b6d1480effc14eb631f5b9f634e99d70))

## [0.11.0](https://github.com/msavdert/homelab/compare/v0.10.0...v0.11.0) (2026-11-17)


### Features

* **observability:** victoria-metrics-k8s-stack with Grafana behind Keycloak realm lab (D42, D43) ([#47](https://github.com/msavdert/homelab/issues/47)) ([f72e66c](https://github.com/msavdert/homelab/commit/f72e66cc71b92e558020b16add6742c58c3bec46))


### Documentation

* close phase 10, Monitoring guide ([#48](https://github.com/msavdert/homelab/issues/48)) ([e7df60b](https://github.com/msavdert/homelab/commit/e7df60b75a92e32717cd4490176edd76d4ded504))
* open phase 10, monitoring with victoria-metrics-k8s-stack (D42, D43) ([#45](https://github.com/msavdert/homelab/issues/45)) ([b802644](https://github.com/msavdert/homelab/commit/b8026448b2c5de4339d22e71eafdaf7bbf405153))

## [0.10.0](https://github.com/msavdert/homelab/compare/v0.9.0...v0.10.0) (2026-11-17)


### Features

* **homepage:** Homepage behind Keycloak realm lab (D41) ([#42](https://github.com/msavdert/homelab/issues/42)) ([4e473ff](https://github.com/msavdert/homelab/commit/4e473ffe3b141853c83f7628cab66514188892da))


### Bug fixes

* **homepage:** mount proxmox.yaml so the read-only root does not crash /api/validate ([#43](https://github.com/msavdert/homelab/issues/43)) ([b833884](https://github.com/msavdert/homelab/commit/b833884a1a8b18a20b432861515096b98aa416e3))


### Documentation

* close phase 9, Homepage guide ([#44](https://github.com/msavdert/homelab/issues/44)) ([1f9b54a](https://github.com/msavdert/homelab/commit/1f9b54a28443083951556d6f87cb63a6e9f56009))
* open phase 9, the start page: Homepage behind Keycloak realm lab (D41) ([#40](https://github.com/msavdert/homelab/issues/40)) ([42e9b03](https://github.com/msavdert/homelab/commit/42e9b036bc78c0483537518cae367f683c913737))

## [0.9.0](https://github.com/msavdert/homelab/compare/v0.8.0...v0.9.0) (2026-11-17)


### Features

* **keycloak:** Keycloak Operator, cluster keycloak-db and Keycloak behind the gateway ([#36](https://github.com/msavdert/homelab/issues/36)) ([cbb2556](https://github.com/msavdert/homelab/commit/cbb2556249d58c381289b3bbea938a51e59d20f7))
* **keycloak:** request 1 GiB of memory, keep the 2 GiB limit (D40) ([#37](https://github.com/msavdert/homelab/issues/37)) ([e6ff256](https://github.com/msavdert/homelab/commit/e6ff256088aaa9775e08172a8ef7563029ae4cda))


### Documentation

* close phase 8, Keycloak guide ([#38](https://github.com/msavdert/homelab/issues/38)) ([93a494a](https://github.com/msavdert/homelab/commit/93a494a4d03955d7b0226b150bd39b5f46513da2))
* open phase 8 with Keycloak, one database cluster per application (D38, D39) ([#34](https://github.com/msavdert/homelab/issues/34)) ([9dc56a2](https://github.com/msavdert/homelab/commit/9dc56a2c30f3d3bd9a2fa387db0fb1a62c9d25d6))

## [0.8.0](https://github.com/msavdert/homelab/compare/v0.7.0...v0.8.0) (2026-11-16)


### Features

* **database:** CloudNativePG operator, Barman Cloud Plugin and cluster postgres ([#30](https://github.com/msavdert/homelab/issues/30)) ([adf2a8e](https://github.com/msavdert/homelab/commit/adf2a8e3675f1bcf7bfb7e7667375dc7204f5303))


### Documentation

* close phase 7, split retention gate step 6 (D37) ([#33](https://github.com/msavdert/homelab/issues/33)) ([f084646](https://github.com/msavdert/homelab/commit/f084646588eb4c2ad2611b7bbd5d2595f7aefe2b))
* database guide for phase 7, gate steps 1 to 5 ([#32](https://github.com/msavdert/homelab/issues/32)) ([458b2d1](https://github.com/msavdert/homelab/commit/458b2d198252e991cd7d077e18c72e4c96be7f2a))
* record the bucket-limited object-storage key for the cluster ([#27](https://github.com/msavdert/homelab/issues/27)) ([b223f4c](https://github.com/msavdert/homelab/commit/b223f4c83a6a04274576ad1b5f44d50ec631dc43))
* rewrite the README, add the MIT license and a contributing note ([#29](https://github.com/msavdert/homelab/issues/29)) ([b31127d](https://github.com/msavdert/homelab/commit/b31127d3f8882a723f325221969aa4ed57e46548))

## [0.7.0](https://github.com/msavdert/homelab/compare/v0.6.0...v0.7.0) (2026-11-16)


### Features

* **storage:** local-path-provisioner on a Talos user volume ([#24](https://github.com/msavdert/homelab/issues/24)) ([4145f3a](https://github.com/msavdert/homelab/commit/4145f3a474698320be99a9edeb3ff953c35cae07))


### Documentation

* add the storage guide and close phase 6 ([#26](https://github.com/msavdert/homelab/issues/26)) ([77eadac](https://github.com/msavdert/homelab/commit/77eadacd1c67c7661d59742c6b1a290b05b6bbe3))

## [0.6.0](https://github.com/msavdert/homelab/compare/v0.5.0...v0.6.0) (2026-11-16)


### Features

* **network:** serve the lab over Envoy Gateway with a Let's Encrypt wildcard ([#21](https://github.com/msavdert/homelab/issues/21)) ([8dea0f5](https://github.com/msavdert/homelab/commit/8dea0f509831eeb154e9ef0c0e2db7978ddf99d0))


### Documentation

* add the ingress guide and close phase 5 ([#23](https://github.com/msavdert/homelab/issues/23)) ([cb84fba](https://github.com/msavdert/homelab/commit/cb84fba675e8c83824264f2da418eda65754e54f))

## [0.5.0](https://github.com/msavdert/homelab/compare/v0.4.0...v0.5.0) (2026-11-15)


### Features

* **external-secrets:** read vault homelab-cluster with External Secrets ([#18](https://github.com/msavdert/homelab/issues/18)) ([84a84f4](https://github.com/msavdert/homelab/commit/84a84f407d97885b6e4590b075e13b37f1465413))


### Documentation

* add the secrets guide and close phase 4 ([#20](https://github.com/msavdert/homelab/issues/20)) ([d65f99c](https://github.com/msavdert/homelab/commit/d65f99cb3d3c7cd61ed78ec7a0fb7d91bf177db3))

## [0.4.0](https://github.com/msavdert/homelab/compare/v0.3.0...v0.4.0) (2026-11-15)


### Features

* **cilium:** annotate the agent pods as managed by Flux ([#16](https://github.com/msavdert/homelab/issues/16)) ([671c856](https://github.com/msavdert/homelab/commit/671c856df4ec50bfec90bb1816d5361564b3e11e))
* **flux:** reconcile the cluster from kubernetes/apps with Flux Operator ([#13](https://github.com/msavdert/homelab/issues/13)) ([519bbc0](https://github.com/msavdert/homelab/commit/519bbc07607de2ce43d8d20aa50e86ca8564c3e7))


### Bug fixes

* **flux:** stop helm-controller from appending the chart digest ([#15](https://github.com/msavdert/homelab/issues/15)) ([409e499](https://github.com/msavdert/homelab/commit/409e499ed8c729f9a45bdf2df8e63f0129a94b2e))


### Documentation

* add the Flux guide and close phase 3 ([#17](https://github.com/msavdert/homelab/issues/17)) ([59a8ea4](https://github.com/msavdert/homelab/commit/59a8ea49cd05c72396693c2729658e72de9233e8))

## [0.3.0](https://github.com/msavdert/homelab/compare/v0.2.0...v0.3.0) (2026-11-15)


### Features

* **talos:** build the cluster with Talos and Cilium ([#11](https://github.com/msavdert/homelab/issues/11)) ([b125224](https://github.com/msavdert/homelab/commit/b12522479f2692d975ed81f55e29839aac250c61))

## [0.2.0](https://github.com/msavdert/homelab/compare/v0.1.0...v0.2.0) (2026-11-15)


### Features

* **infra:** create the three Talos nodes with OpenTofu ([#9](https://github.com/msavdert/homelab/issues/9)) ([f299813](https://github.com/msavdert/homelab/commit/f299813d9a981ad0c41a998b64f0411eeddb04fe))

## 0.1.0 (2026-11-15)


### Features

* design, rules and host preparation for the lab ([3622216](https://github.com/msavdert/homelab/commit/362221651d096019ca9ce28844040353e6742e11))


### Documentation

* add the repository guide and close phase 0 ([#8](https://github.com/msavdert/homelab/issues/8)) ([1f1a72d](https://github.com/msavdert/homelab/commit/1f1a72da018d7bc9443f5afb2871acf34c1655a7))
* record the tailnet reachability test from the owner's device ([#1](https://github.com/msavdert/homelab/issues/1)) ([2a3a663](https://github.com/msavdert/homelab/commit/2a3a6631e8a9efe33b9077a558bfcda19f3b7f75))
