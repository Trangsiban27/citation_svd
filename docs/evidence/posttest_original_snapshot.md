# Snapshot thực nghiệm E1 gốc

Lần đọc: 2026-12-19T09:47:05+00:00. Snapshot chỉ đọc các artifact hiện có và ghi checksum. Cột **khớp** chỉ áp dụng khi có checksum tham chiếu trong hồ sơ cũ. **Ghi nhận lần này** là dấu mốc để so sánh lần kiểm tra sau. Các tệp cấp bản ghi dưới `data_processed/` vẫn lưu cục bộ.

| Phân vùng | Query | Hệ thống | Dòng ranking | Cặp trong pool | Commit tạo pool | Thời điểm UTC |
|---|---:|---|---:|---:|---|---|
| Development | 10 | E1_T0, E1_T1_k100, E1_T1_k200, E1_T1_k25, E1_T1_k50 | 500 | 393 | `a77471e076e0b9261e3bfcc8beae1d66538d9b6b` | 2026-12-18T12:31:35.623589+00:00 |
| Test | 30 | E1_T0, E1_T1_k50 | 600 | 585 | `b4cf98a` | 2026-12-18T15:17:31.841053+00:00 |

Các commit nguồn còn trong repo: `8ea7576`, `3590d92`, `b4cf98a`, `cac323b`. Run ID chi tiết nằm trong hai tệp `runs.csv` được hash trong bảng.

| Artifact | Byte | SHA-256 | Đối chiếu | Nguồn checksum |
|---|---:|---|---|---|
| `audit/assigned_files.csv` | 4428 | `8acf36d513cb56ec0d4113b66497c4724b6877654da7942a816eb3b1c29f98dd` | ghi nhận lần này | — |
| `audit/file_fingerprints.csv` | 3329 | `ca7cfce49ab7797c758b3def328a9f9c8caebb337809483723ed59268f7fb075` | ghi nhận lần này | — |
| `audit/manifest.csv` | 4786 | `807eb72a6fc24165828cf191608c765019eb43d2565b74354060aff9636fec68` | ghi nhận lần này | — |
| `config/experiment_config.lock.json` | 5891 | `605bc4329a2d442a995d03330157dabf1adc723f0cfd701fa6be2869a718ca57` | khớp | Phụ lục G12 |
| `config/svd_e1_test_k50_locked.json` | 516 | `1cf4df03797ace9e846d4b93f9617feec1a6ed3be25b37d01fa4527157bcbddc` | khớp | Phụ lục G12 |
| `config/tfidf_baseline_v1.json` | 605 | `2e99c10e8e878e398809382245b4a9c2afeec74019094a201a5ce20a5d03ece9` | khớp | Phụ lục G12 |
| `data_processed/corpus_title_current_14_v1/corpus_doi_list.txt` | 1043813 | `59694a9b392e05815852c26df8d7f520fa86490fa5d07e44eecde3d9a6feb227` | khớp | Phụ lục G12 |
| `data_processed/corpus_title_current_14_v1/corpus_funnel.json` | 935 | `a38925673464a1293c8ffbcb5ea2501d5f1194a1fa96774189dd0e5c913b8c3d` | ghi nhận lần này | — |
| `data_processed/corpus_title_current_14_v1/corpus_manifest.csv` | 14890884 | `7cace168dd8a909bcf547d579ae24052c6dfc9662e1c551d63ed00c51ddcb33c` | khớp | Phụ lục G12 |
| `data_processed/g1_audit_current_14/audit_log.jsonl` | 461960 | `8e4fd400735d57b785cb40028cb97e2239288e52f48510dd7dc26c642ddcb932` | ghi nhận lần này | — |
| `data_processed/g7_dev_pool_current_14_q40_v1/development_metrics_v1/development_metrics_manifest.json` | 1175 | `e78859f94566a2989b1bfd5afc8e2dec193428b3754ac72136f22165e782134e` | khớp | Phụ lục G12 |
| `data_processed/g7_dev_pool_current_14_q40_v1/development_metrics_v1/development_metrics_summary.json` | 10544 | `e97e1df89daab9c47cb2942256660ccaf18011ae59ba0ab55cab11b2f4b9a56f` | khớp | Phụ lục G12 |
| `data_processed/g7_dev_pool_current_14_q40_v1/development_metrics_v1/development_ndcg_per_query.csv` | 10378 | `b863b224963d1f693f7cf5ca762b79985815188a2c4213a18a3dd7ef3409c75a` | khớp | Metrics manifest |
| `data_processed/g7_dev_pool_current_14_q40_v1/owner_annotation/blind_manifest.json` | 1125 | `68be53fc71a34a3a0fae3f9f0926896947dc54101a9df47631a61768cc0beb05` | ghi nhận lần này | — |
| `data_processed/g7_dev_pool_current_14_q40_v1/owner_annotation/blind_screen_development.csv` | 93331 | `37b5471961be38252b35231b9875db826a54784f19fd1feee0f93ce0caff0ccb` | ghi nhận lần này | — |
| `data_processed/g7_dev_pool_current_14_q40_v1/owner_annotation/owner_change_log_blinded.csv` | 5309 | `60b39d5450444b0a7d4b69666a692de009a33464f5152c0b7ddf39ea891615ab` | ghi nhận lần này | — |
| `data_processed/g7_dev_pool_current_14_q40_v1/owner_annotation/owner_judgments.csv` | 41376 | `fd7ba3a5436cbce4cf3f084436da9c38a3b5f38f78d5512aa49aaeb96963fa77` | ghi nhận lần này | — |
| `data_processed/g7_dev_pool_current_14_q40_v1/owner_annotation/owner_review_log_blinded.csv` | 166104 | `5a0077c90e673508b493dc726a6d235f87f9f886206e3efc678dd835a6ff2004` | ghi nhận lần này | — |
| `data_processed/g7_dev_pool_current_14_q40_v1/owner_annotation/owner_review_manifest.json` | 1602 | `d0307770881e34f9a7fec28ed23c8e4afee1de1a0b156a9e03295bba79c92d35` | ghi nhận lần này | — |
| `data_processed/g7_dev_pool_current_14_q40_v1/pool.csv` | 82190 | `725d3cdeeb8e93b92c76559f9547936e266e493c57384fc30f479e6706f9a8fe` | khớp | Pool manifest |
| `data_processed/g7_dev_pool_current_14_q40_v1/pool_manifest.json` | 1470 | `bad4b6b68417a6130d17295fa915707a0e48f7e982c767b7845c00e6b6f5053d` | khớp | Phụ lục G12 |
| `data_processed/g7_dev_pool_current_14_q40_v1/pool_sources.csv` | 66757 | `2e8f5924c56cf2b4345f97e4a2bec4d3475d864c87448db7443900832cf9da04` | khớp | Pool manifest |
| `data_processed/g7_dev_pool_current_14_q40_v1/qrels_frozen/qrels_dev_current_14_q40_v1_2026-12-18.csv` | 93550 | `f9baf838c2b025103f492ee5a2ed69f283bb0c73d8a4b16e270c02e6e5360720` | khớp | Phụ lục G12 |
| `data_processed/g7_dev_pool_current_14_q40_v1/qrels_frozen/qrels_dev_current_14_q40_v1_2026-12-18_manifest.json` | 1915 | `ba93338f4bdde62d0fe0fe6a295ede1e80225e2382f02bed925a8051e6bf837c` | ghi nhận lần này | — |
| `data_processed/g7_dev_pool_current_14_q40_v1/query_diagnostics.csv` | 5909 | `de236eb310a0eadb9ae2e4c3a7f7cc758d6e6bafb094ba854f0e8baf1d1aa99d` | khớp | Pool manifest |
| `data_processed/g7_dev_pool_current_14_q40_v1/rankings.csv` | 89509 | `f72c5f273d5f65eea7587a77ac4160061cb6249d16fa11dd57bc17854caa9b5f` | khớp | Pool manifest |
| `data_processed/g7_dev_pool_current_14_q40_v1/restricted_mapping/blind_item_mapping.csv` | 46299 | `37e26c3e334d4214d46e192ed4d65a8066bf81e8944da663351f507add6dfdaa` | khớp | Phụ lục G12 |
| `data_processed/g7_dev_pool_current_14_q40_v1/runs.csv` | 2455 | `0d46456ef9c2fce0d4aa513d5cc9225a19fa8d0bf132a8978fa12afd72619803` | khớp | Pool manifest |
| `data_processed/g9_test_pool_current_14_q40_v1/final_metrics_docker/test_metrics_manifest.json` | 1440 | `de189ede731ca7571c669b2227a78f6d6bd19c365090b8aba728171fd48d1a78` | khớp | Phụ lục G12 |
| `data_processed/g9_test_pool_current_14_q40_v1/final_metrics_docker/test_metrics_per_query.csv` | 18030 | `2e54c525cbe72fe9fc1d3ab6d15c64ae0a6fb09215e9033c378b3f8b051a6ad1` | khớp | Metrics manifest |
| `data_processed/g9_test_pool_current_14_q40_v1/final_metrics_docker/test_metrics_summary.json` | 28651 | `2b9566948c397106d6936519572d2206b288c2e4f373507632297f515d56ca26` | khớp | Phụ lục G12 |
| `data_processed/g9_test_pool_current_14_q40_v1/owner_annotation/blind_manifest.json` | 962 | `910528a40a11f59e4c97f8f1638e1a31357b05dfdcd3ca8cdae06bd48f6b5959` | ghi nhận lần này | — |
| `data_processed/g9_test_pool_current_14_q40_v1/owner_annotation/blind_screen_test.csv` | 112572 | `dce0aad44ee0e728d58d661e07d9fa0a61a6576e2d6d2871b35dec6b5ec7b211` | ghi nhận lần này | — |
| `data_processed/g9_test_pool_current_14_q40_v1/owner_annotation/owner_action_queue_test.csv` | 11911 | `0ce7a282955e35c9ae9b55a9942ff57b26a71328b9527acfa9d9aa4128836eaa` | ghi nhận lần này | — |
| `data_processed/g9_test_pool_current_14_q40_v1/owner_annotation/owner_action_queue_test_manifest.json` | 879 | `d228e329205e7aa3f8d3c704927e3a2b3327b12613a1998f3aaad0fbfc323fc8` | ghi nhận lần này | — |
| `data_processed/g9_test_pool_current_14_q40_v1/owner_annotation/owner_change_log_blinded.csv` | 15432 | `a73c12106bd7b0b1a397d9bd1ba41c136323bac6db2fd878e21a1a85a9125d41` | ghi nhận lần này | — |
| `data_processed/g9_test_pool_current_14_q40_v1/owner_annotation/owner_judgments.csv` | 61536 | `5d1ccc37457c784feb7ff318ab40d9af2549516185e02f0f32c21b0d7af0cf3f` | ghi nhận lần này | — |
| `data_processed/g9_test_pool_current_14_q40_v1/owner_annotation/owner_review_log_blinded.csv` | 207204 | `2416bdc4b6a4c70bbaaf49b2fcc6b5588ec551e35470ba025bcb7adffc1b8c0d` | ghi nhận lần này | — |
| `data_processed/g9_test_pool_current_14_q40_v1/owner_annotation/owner_review_log_initial_audit.csv` | 195086 | `4890cf39407f2fb42de935d91533fbd7afdbb571e282fdc97796caeb55a02a3c` | ghi nhận lần này | — |
| `data_processed/g9_test_pool_current_14_q40_v1/owner_annotation/owner_review_manifest.json` | 3406 | `db28f286eefafa223c679485362ed95adcb016f633244ba4710b639bea136682` | ghi nhận lần này | — |
| `data_processed/g9_test_pool_current_14_q40_v1/pool.csv` | 109044 | `098dee31be94911929fbe36a1abceba4fc407563cb54a5ab140333476a3709f8` | khớp | Pool manifest |
| `data_processed/g9_test_pool_current_14_q40_v1/pool_manifest.json` | 1558 | `b8247216facc3e5eb29927e6104be5030b4761e2bcf3d1a23aa32779aaa06af1` | khớp | Phụ lục G12 |
| `data_processed/g9_test_pool_current_14_q40_v1/pool_sources.csv` | 76119 | `1ed67b061b6418fa13fa477d600796d8444773772f2275b9f26687c7e28e0890` | khớp | Pool manifest |
| `data_processed/g9_test_pool_current_14_q40_v1/qrels_frozen/qrels_owner_ratification_after_metrics_2026-12-19.json` | 1318 | `e3868ca84b47548c24eeda9db8051ecf2c748c235eb1aa269cb890a53faf7a0c` | khớp | Phụ lục G12 |
| `data_processed/g9_test_pool_current_14_q40_v1/qrels_frozen/qrels_test_current_14_q40_v1_2026-12-19.csv` | 134197 | `ebe552fe29c7e8ac04626c6516ce28fa7ef377a671bb6e2f239a0b334921aa34` | khớp | Phụ lục G12 |
| `data_processed/g9_test_pool_current_14_q40_v1/qrels_frozen/qrels_test_current_14_q40_v1_2026-12-19_manifest.json` | 1920 | `c47f18a13f2822f66b10700738545e4f74739674d67a545f0c2a2aa8837c01cc` | khớp | Phụ lục G12 |
| `data_processed/g9_test_pool_current_14_q40_v1/query_diagnostics.csv` | 7732 | `fb15cb376a7da4851ba7494a449681f0774ea173e0efba5369c6b661459eae54` | khớp | Pool manifest |
| `data_processed/g9_test_pool_current_14_q40_v1/rankings.csv` | 104036 | `710e0ff5e309227f1f8d40a87ce00558ea7813b2b10f22ea0992456fda9ed820` | khớp | Pool manifest |
| `data_processed/g9_test_pool_current_14_q40_v1/restricted_mapping/blind_item_mapping.csv` | 63906 | `5ad2bb4997e1bdf7b0635c721a32992e343f8b2ab6204d664e24015cadd6b9fc` | khớp | Phụ lục G12 |
| `data_processed/g9_test_pool_current_14_q40_v1/runs.csv` | 1109 | `09b1ae8ba531c2a8fdf341a3662023b221308320280beab9558ec5d16cd8a9ec` | khớp | Pool manifest |
| `data_processed/g9_test_pool_current_14_q40_v1/unblinded_draft/evaluation_eligibility.csv` | 1614 | `0d6c3b74e25f747bba12150c0cd19dc9dcde9a1105c03503ad01f8b38b4b26ab` | khớp | Phụ lục G12 |
| `data_processed/lsa_e1_test_locked_k50/lsa_components.npy` | 4311928 | `b5b0a5a8e809f983a716af7dada7198a564fa058449cc3ada9401cd1d8de89e5` | khớp | Phụ lục G12 |
| `data_processed/lsa_e1_test_locked_k50/lsa_embeddings_l2.npy` | 7804328 | `bcfd92213d960c963cdef20c342f418fa57e178ce706e70880596b4077dd0c7a` | khớp | Phụ lục G12 |
| `data_processed/lsa_e1_test_locked_k50/lsa_metadata.json` | 1645 | `02d9d73e2f6fb697cff39aa5b966d36e376df20584f9364ab2b7527506b649e3` | khớp | Phụ lục G12 |
| `data_processed/lsa_e1_test_locked_k50/lsa_model.joblib` | 4062742 | `3633427a7d9b2b914c9a06a61152a9f2f0a5cb0a6e3990a576d696256c6d34fb` | khớp | Phụ lục G12 |
| `data_processed/lsa_g7_dev_k100/lsa_components.npy` | 8623728 | `c2c360fccf9410b0d34b314b9afc81229a914764a13601a2ae2091e37da2e81f` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k100/lsa_embeddings_l2.npy` | 15608528 | `2d7076d87d34fa686db56f310cd8f562daf8514243445925cb8eb7d98a62da22` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k100/lsa_metadata.json` | 1647 | `e93cfc39cd0d221ea9fc9279c449f45b99b333dfea1dbea31edc029db3b7df18` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k100/lsa_model.joblib` | 8130700 | `99a3df6100d09bce9012a889b85433ed24a1fb7123d0f9146215d6b44557b488` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k100/lsa_projection_norms.npy` | 156212 | `b627c70cfed213f4d9018169fb0b4bf9c5a1b96a2bdb1fa2b7225c33bd20b040` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k100/singular_values.csv` | 2128 | `69d770e15ed586b6eabaf9cec69f3bc19705665f3e6d0eb3c6ad0675be96bd63` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k100/svd_summary.csv` | 195 | `ed992ade21536efc5496e3d52564a921ec455eb4ce9ca92d7fe0825a32112c09` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k200/lsa_components.npy` | 17247328 | `df56248411c546479571034176ec0cfccfb4a1592deb41830be23ab5996537d1` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k200/lsa_embeddings_l2.npy` | 31216928 | `09b2fbcdd46859cbeb34270ee77cf9fd422412be2942ac1bcc8e32290c7f736e` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k200/lsa_metadata.json` | 1646 | `63af79690c0fbd2eb66d01e6b9931f56f54b490e57a5d0d240bc1b8fdc6b0fb8` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k200/lsa_model.joblib` | 16264635 | `79afc258936f2764eea848fbf710a8134c2b10f1d86f3dc6cb5c21fc6bb99244` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k200/lsa_projection_norms.npy` | 156212 | `1f685a405de46aa2037d36a606d414032d55457c9b7385f41f1482f5dccf35ed` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k200/singular_values.csv` | 4310 | `578b45fbfa83aa17ef0c887f5568a3a6aa2826889ac07682d79565ffbb7ac364` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k200/svd_summary.csv` | 195 | `50e3db0766eacc0f8858257c1cc9cfb00def7c33e6b6cbdde56199ffd5bc201c` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k25/lsa_components.npy` | 2156028 | `fa56d0b90e9cb583221d160b6dd1a1605754d4c98dadac6695d4242147db3c0c` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k25/lsa_embeddings_l2.npy` | 3902228 | `c3e5e924440d215b2af9ee1fc4e16d4f9f78f1b44795e3d7c278c6c1df94f6c9` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k25/lsa_metadata.json` | 1643 | `3aa9e7bbc20e70c22d59e8cb84e148c9f137616a7f217a5cbbbd18022196129f` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k25/lsa_model.joblib` | 2027912 | `c0b9a88319095570a5bc68669295edbc8ef1be36593d2189552792856473dde1` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k25/lsa_projection_norms.npy` | 156212 | `8b5b41efd123c1975d7016bb7cd757dae6370f4d3156cca643e4c8c2acd053ed` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k25/singular_values.csv` | 548 | `c1ca02263bc7a5cb0a1c76bbcd21051bb11673ad6d546be20192c511d48ee8c2` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k25/svd_summary.csv` | 194 | `bc9e7ff8ce9b9091cb980202eaee58f68e76102dad7415278eb1dbe97cd75b46` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k50/lsa_components.npy` | 4311928 | `b5b0a5a8e809f983a716af7dada7198a564fa058449cc3ada9401cd1d8de89e5` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k50/lsa_embeddings_l2.npy` | 7804328 | `bcfd92213d960c963cdef20c342f418fa57e178ce706e70880596b4077dd0c7a` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k50/lsa_metadata.json` | 1642 | `4dc8ec45b9f20060b3a3c25f6be7b5f5cc69f23288a86d3ea1f18c6f0aa9a013` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k50/lsa_model.joblib` | 4062742 | `3633427a7d9b2b914c9a06a61152a9f2f0a5cb0a6e3990a576d696256c6d34fb` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k50/lsa_projection_norms.npy` | 156212 | `7870b2d0cbb0e4eb68012cd14c6b9e592af2a5f9e27a82dcf347fae8f0be20a5` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k50/singular_values.csv` | 1075 | `f6793de21205fb0dbffc32ea8bc43cdeaf61123160ef21bc84602e6340e9c85d` | ghi nhận lần này | — |
| `data_processed/lsa_g7_dev_k50/svd_summary.csv` | 192 | `644b06a14c1b36fe246e6737ddffe63ae777dcc20bda52d74b30def2987f9f7c` | ghi nhận lần này | — |
| `data_processed/tfidf_current_14_v1_checked/tfidf_index_map.csv` | 3177929 | `481ec1e7401a1bbff697dbab254204abbca843db471890205a1cdef8d67e9375` | khớp | Phụ lục G12 |
| `data_processed/tfidf_current_14_v1_checked/tfidf_matrix.npz` | 1893749 | `6ab744b253e12df631b75afd75c658d93dc7f59fe01dd6005a4b36ddf0aebf63` | khớp | Phụ lục G12 |
| `data_processed/tfidf_current_14_v1_checked/tfidf_metadata.json` | 1441 | `05672fc90ed279eeeb76f86b60acaafa657c590d7b5f084a5153932fa540a8e9` | khớp | Phụ lục G12 |
| `data_processed/tfidf_current_14_v1_checked/tfidf_vectorizer.joblib` | 234517 | `4dd78912c1bb354d44c8699bef365f5dc6324fc6bdf45fe025f6069aa32eb2ac` | khớp | Phụ lục G12 |
| `queries/queries_current_14_v1.csv` | 16157 | `5f284ac6bb81370b1b4766c75384903b8f0660a64cc35b2f849622d37714d7e5` | khớp | Phụ lục G12 |
| `queries/query_set_current_14_v1_manifest.json` | 1049 | `0af51cd466b40d36766c2084d45bfc49ec58c044e72d9e8e471ce33fd6372f1b` | khớp | Phụ lục G12 |

## Mục chưa có

- data_processed/parser_gold.csv. Chưa gán gold theo quyết định chủ dự án.
- Danh sách DOI của phép đếm sơ bộ 39.765. Chưa xác định được artifact của đề cương v6.
- Biên bản lượt tái lập độc lập RPT-14. Chủ dự án yêu cầu tạm bỏ qua.
