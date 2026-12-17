"""Lettering for street signs, club stands and other background pictures."""
from collections import Counter

import cardtype
import lettering


# DATA2 sector, scene number, sector count and SHA-256 of the source block.
BACKGROUNDS = {
    406: (7, 111, '473ec12307db867004780a1a80c1113c17e3ae2916406691c74d92364550bca4'),
    3762: (45, 81, 'f697fa75c4fa22f01528ea153a8c7e975f6ead3ee408f8f7ef3f7c7ba93ad89e'),
    3843: (46, 80, '83267e36261432bf0b7cd80d4bd9b091cae01bf2eb8d3c1c7369dba20085d80e'),
    9048: (110, 85, '0ddf52eac57be8538978798a84fb44b422ce1e1f638a28f404dc4dd914b74648'),
    9133: (111, 80, '082768bd66404adcb5eb9947881274338c561209000741d06a443c5103a4c728'),
    9582: (116, 85, '744f03fe67af7bb3091f561fd4ff8febb4fd20bc2d3c5eee8fbc75ccd6768c21'),
    9667: (117, 86, 'e0aa8e12f4842524e149e3299510be68c192da8f03f1d1b2344a35588f9368b7'),
    9753: (118, 82, '8de8e54bcf5c33e89a9f2cb2053c7de1c8b43b37dd17fce646e64ec030721ba7'),
    9835: (119, 84, 'e4840cd8ee5b6d07f4f8bcac4fec57508264f28da214aba82cd6f820d5c9c90d'),
    10003: (121, 80, 'bde148579beb78d50eb6ce5472a03f8f2c8899220cc4ea2163e93a9c4323e244'),
    10168: (123, 74, '3dfc343a432171de485583d0fa6790875c1aba8eb3cae114462f08e9772d1f9b'),
    10242: (124, 84, '75065f2512a1178029ec41de253a105d91818f674f072917cc45bbca800d7901'),
    10326: (125, 70, '8085f82af8125bf7ca865a102053b76df74ae07dd23c6b28cfd69eb55cbd1d8e'),
    10396: (126, 72, '82da480f4bf44550b756ee844d275a858a3be3fa60b663b84db1c2c4c79aca26'),
    10468: (127, 71, 'ea7666ad38717203114626059dcb001d28510936487dc76d0828384ead843fb5'),
    10539: (128, 72, '83e01178cbdb125bb33607aeeea84df717ffb5d5ec63fc28f9a297b14d83e33a'),
    15870: (196, 77, '135f901217fe0b0b84b49f0112e3778540b1fd77ceb82327dc3ca8cb4d92b80f'),
    15947: (197, 78, '05f01430f2a71df8fc1295d04219f97d4997aa87663d19634e2b45882af44447'),
    16025: (198, 76, 'b7737c8ad2287911f045668b0f1fe049657d55a1ee9391954f51c6a338b417dd'),
    16101: (199, 78, '05f01430f2a71df8fc1295d04219f97d4997aa87663d19634e2b45882af44447'),
    16179: (200, 74, '6d8bf8ad835df19e1bb369c935ee487573a61af64869c2aa00d47bd4b0ada9cc'),
    16253: (201, 78, 'a185b464ccb7057203959c2139a20e70f8d3e3ef0f18619b5c0cddd6e12a3af9'),
    16331: (202, 74, '93bebd69b835cb6505348cd6be2ac0570e1f952bad5cd2974c02af8c10fb5209'),
    16405: (203, 84, '0d58352d1c96a854da50a334f0558c803cd1e470b710fd8d6b6e3d56dcac8952'),
    16489: (204, 83, '4c1591516a988c21ee09e36331fb463cfd5f87cdfec19099046dcf58db22d785'),
    16572: (205, 84, '1eee13b02b14946c2650cdebc406db7a749c4f537e3588343330aea7dc96f024'),
    16811: (208, 87, '5a965cf6761159df172c7721e39b2727675a0c8e6370b01f92da4111ecd6a87e'),
    16898: (209, 87, 'e36b14b8ed6987072755158dc196a4ad6ca92cf365af0ecc88554d42f06765ec'),
    16985: (210, 86, '429e1394a12c22f2582754d158242017fc213f9decd78e2c87cfa24515af5f14'),
    17071: (211, 86, 'd9b7a565ce524929e72c4dce5531a2cefcd998ea3d5b0fb0dcae27c62c3845a9'),
    17303: (214, 84, 'b641011ad7a7ebfc9f7122a42bccfc2408675838955317d078904246fcb267b9'),
    17387: (215, 84, 'a8369ccea6f83e817d07cad764788a8b7bb45ee5bdddc30d94cbbfe4ee46a300'),
    17471: (216, 88, '9569762b2a821bdd16a1e03c400302443648a62360d16278f01b8885047dc28e'),
    17559: (217, 87, 'aab8f1aa73f2501f7cfaffc444ea6cfc6ad281a79e1883bb2037432cb991a89e'),
    17646: (218, 87, '13d8caee7d9032378881148744ee366a3e6910f5ef8d126d4216531a493586a8'),
    17733: (219, 87, '504d5797d72cbc83df5f4676e489b816a824fc21e3881303f51164dbb178dfce'),
    17820: (220, 91, 'ce88f221a484915e6ccd4bc0c582133d71de5ea9033d47c83335b59fb3ebb414'),
    17911: (221, 92, '26b6f5626cc6ccc5c44f090cefbae9283e6f9723a39b5a1825ab0b25dc25bb76'),
    18003: (222, 83, 'd98d1afa7e87fb899e5cceb8d6c69d031a0822f7e3fdb63851c30c29d2fe7a9d'),
    18086: (223, 84, '7e9fecdbdbccd677fb959511f95e640f321fec18e5d806ddc31f9355a994a2db'),
    18170: (224, 87, 'b18f30e080a7b76a15afa9cc956fb18d9d2039825099db680f38ffe60d7a5122'),
    18257: (225, 83, '2eee3b5318bdfefc6884408d0d96461a1da9349b76d11e548073bec646f2690e'),
    18340: (226, 83, '160c856295001a02b77d9f53a0cb2d02a7b83d48744765e2c14e711c24510052'),
    18423: (227, 87, '91e79bbdc50624f66b2433221f9a30b6d65c4f25d49cfe5cd33a6360e34ec51d'),
    19594: (240, 73, '851c9e7502caaa382dc5188ed303b3cc87ba743d16e221986ce6b892070e889e'),
    19667: (241, 90, 'd92f412b37f3ca6347c5b2e90927504edcfb471e6df058590bc3ad5027beee80'),
    19757: (242, 72, '4a645ddba14bec4542d78606ec49d77b3a5af15e3ca5b455870641e7e881b6ad'),
    19829: (243, 89, 'a8c0353c731f686161b0feed298f08e1628d4a54bf675faf8e98e64fce791397'),
    19918: (244, 74, '895a0df363432f6ef80848214295b5dba601cda14f4ad5b2a72ac3d0e74bdeb9'),
    19992: (245, 68, '5231b91a6116117e0934d1f0556a6675298a9f590f1c1dfb62b6457e4d93c10a'),
    20060: (246, 77, '148299f34a7ca29e48e7a46a8defea900846c1294a2214f4949fe1032861e4aa'),
    20137: (247, 68, '9a1a854a275dbe6966444e0fe967dc5901673d303c8ae2367f34fe42ac5baa03'),
    21746: (267, 70, '229bb719ccd3d73606a059aafa35222b6acfc5369aed0e087a4829a27d8341b9'),
    23348: (287, 87, '8b843b590d85caa02e513cad17a13a446a2ccc5e8eb7784daf4ad658b4ad446d'),
    23435: (288, 89, '75a2c51ad302302c19b926af42f10786af4df59d94499174afd9560896ce1200'),
    23524: (289, 86, 'e9397545f9f323fb2ea25dbf95f63c87ead2b2f57943ba4e6025246ba5171798'),
    23610: (290, 90, '6cc19abef9be0fe8cbfb19e7abb82c3e493cc85e6a8231dc4f637de2d07b48d2'),
    23700: (291, 87, '6ec045acc3d443660a60c9cc5c5e162567c342b668a655e82230636497f669b1'),
    25187: (309, 78, '278efdf061a248cfe6e5838077d00a7ade4b380a2d47cc3c87d3d18fbf81900b'),
    25265: (310, 78, 'b396c24aff3b66fbb51f771839e2bbbd5f097926e89f493eef33e15c495b8f4b'),
    25343: (311, 81, 'd8a18aeedfbdb3b856b3aa0555d889135c871af710bad5f0fa97b0d13816c412'),
    25424: (312, 81, 'ae01007e3a5c60aef035ab2b66b3754fc3cafaa811917cc861df9b5a6949edec'),
    25505: (313, 80, 'c1f0cfe213d56d84992c59ace72e2c47abff46bf93ca4a15bb4bb21d0a31cfa8'),
    25585: (314, 80, 'a6b0cee8005e03267160e2814a203dffcb2f10a70666400f865d65b3cea39eba'),
    26563: (325, 75, '7c46e4ea06f5d327232d86a5c310ab0c46c4a5c78e12daa9dfc6c763f6201a46'),
    26638: (326, 75, '18c7a920d19c7de03e7cc4373af58e4bfa1791e9f5eb1ae7831ddba44ba54fb7'),
    26713: (327, 74, 'a8ef633ded7c9c277a179bf6c6b9db6afc860cb1b01cc6994abd0017f485f51c'),
    26787: (328, 75, '14f09d1f9e50c45546089e9dc7b537fe8739322ab9805bb59aeb120cdae9b6e8'),
    27588: (338, 83, '22f484a5f9b6c99277f723d587a41fba4af99b4175d0a320d53a9d5eb0120eed'),
    27671: (339, 86, '042b7fe33e4c7ebd4245d65a41f6f798c7b84f50525b7dfefb5c1246f5d3afac'),
    27757: (340, 85, '6510bebcf0f2a66b8a90e648d98f2c0ff327c93d7f604f2c018e57fa10daa6be'),
    28022: (344, 84, 'dcb07e697c4bd59e97a2d1178d4dfab323419038f52dfdfc5f7a47074c91988c'),
    28106: (345, 84, '530fdb0d854685232458c460c85a95e4cde1e9f554eccee07d85d8203104c83b'),
    28190: (346, 82, 'dbed19489db02e0c809fc92bd54364b2b4cb4e0db7192108ce365ddaa9801ad3'),
    28272: (347, 82, '877c749ca898a8dd456d3e55e11ddd6c2cf2b8d62bac8965bf30a3f1b94ad3b4'),
    28354: (348, 83, '366f18247f89fa248be4cb2ea73c4e8ceffb2eb3735ee1ac823c9ea1754a27fe'),
    28437: (349, 83, '32f78d14bf261a36b0c7946ae586a25d512533fed8eefeccdd850f5da03b3b5b'),
    28520: (350, 82, 'dbed19489db02e0c809fc92bd54364b2b4cb4e0db7192108ce365ddaa9801ad3'),
    28602: (351, 82, '877c749ca898a8dd456d3e55e11ddd6c2cf2b8d62bac8965bf30a3f1b94ad3b4'),
    28684: (352, 82, '9248453a342c116d71a87e7981b1104ec7c6570b6ea4a4be3d73698c312c8ef6'),
    28766: (353, 81, '39394a7427250f6cb1ab9e7fe3295212a76899a5884a54f7a140bbab7864695a'),
    28847: (354, 84, '90db225c756eec0e187f66c40f3dbfdcb8f6f89c428cd0c66ed6aaebb7c3f765'),
    28931: (355, 81, 'bf17c2b30322ee3b1d4ddf015791b7746173e1fc6aa5733880e159aa2d97706d'),
    29012: (356, 82, 'a9bc675ee262acee641328a1bb0c3e9ae24b2594bba84b85822e10a58a598424'),
    29094: (357, 82, 'af82c8701d5b163429854c0d86598f048dace3d314c7a1eb9f7d636e9eea560f'),
    30728: (378, 81, '32d8e4237bb278ac334fb68ed64182dc35ae6a0de1df218f686af36df282060e'),
    30809: (379, 80, 'b23299228bb6fd70c6cbb1868539b9f5f0ebcd135edccbab5404572371b6b749'),
    30889: (380, 80, '81f60801219f8bd8e15d52d540c83baa37be4a6f327b11923e50e8a7ca8e3e2e'),
    30969: (381, 79, 'c027025292d1fd0ff99bf111e2cc4ef28523b1d837891799f894e2bc90da964f'),
    32975: (407, 74, 'ba90f90ad753b653521c0962e6ef6eeb7d5d359f0e9b1c6dd65a11e033233762'),
    33049: (408, 74, 'af3ca78acdb31973e98d04e2f28ce988204199c4be8578e4c3847b96f4037198'),
    33123: (409, 73, '0b4fba9fe409abf28ea27ffb87e881f2ea9e1e672250c34c89fb421e96e869f9'),
    33196: (410, 73, 'b5ac31e0b8a77a4a93813731af5f285429126d2524979f5c42b64d266350eb82'),
    33269: (411, 73, '5819dac62a748a9db948df6b0d147ec79f509f2a2b4440f5ef420a5198deae56'),
    33342: (412, 70, '4d2d5078b822ef8cd73116db513bff9865cb48e60e0e7458b7165917699b92a6'),
    35419: (436, 77, 'aee8da045c79e010537b9aac28a142f3504e4416bfabf906f83b36bf2fba1161'),
    35496: (437, 76, 'c16e30d5f1ec6ef7d0d9d0a4db8f7f3d2c970a93f1ad4f3c60f4854309202715'),
    35649: (439, 76, '2021811c1142ca2a7ed431cabd17842d478aa3ec7ab71f58d6fe2ad4baeaf4f7'),
    35725: (440, 76, '683ffd119bd30a1eb180f64bf8b5fd6edd2aa9e13e1259a415d740373209cd70'),
    35801: (441, 76, 'b2a6a11f188ff241ff7dfc26245bef8f1cd84b78f8c2da3858d9f57c5ab4c654'),
    35877: (442, 76, '15d0f1f5c38c82139ef24280c6cdd8be99b207a0379ddf0335569a6b609d0fd7'),
    35953: (443, 75, 'a0c91ce075ff43ff229ef7c8ca8010ae59fbce9ffd5eaa6ea1aacee4690311d7'),
    36324: (448, 76, 'f7ce2bdbf7c788edac65f455defaadd87ae207bff7ac065438284de5bbf779c7'),
    36400: (449, 77, 'c442f5b30b89dd8007c49c722857bc710283b8f651a836a8d9d49ed2a081df70'),
    36477: (450, 88, '0559e202d215a406777f5860303d152144606a63db5262727286d89a06b21615'),
    36691: (453, 76, '08d3f229e75a5cd8e84f374e34ada9648865015d83f484bc03efa43802f9d94e'),
    36767: (454, 83, 'bec60d521785c6ee4e67fe8d9f2db114bc16e6eef5880dcf279c92903316ff09'),
    36850: (455, 67, '65696c5496b62ccd27049c869cf7ce39827f20f15bc16c2ad37c16a2295db4bf'),
    37691: (466, 75, '380a359f5384f8ce14ed80372b48a56ddba69d12960d023a58a9ca09a0f42be9'),
    37766: (467, 85, 'a9274d8ae4e7956719e09d860a9612ec10044e31ea1772cbfa47ff2ac6b4f1c0'),
    37851: (468, 78, '4b39d8b034ab63c8a005bbf68bfe84652628d881898e277ca297c6b7bb92103b'),
    38224: (473, 88, '394325cc42f7f6d6c454ef5cd93885ca70d6c4cf28394328a2f2b95a277a1f07'),
    38312: (474, 85, 'b55b1ffe2ee2324d6578cf3cbf166b7c947439bdd1621ec3c9be099924fe94a1'),
    38397: (475, 77, 'bd8190088102e01ce59e0487ea96fc57802ed07a538e7660419398d46e78cb11'),
    38474: (476, 89, '03e00572f973e1f7ac55826f7a7299b50c8832d06b3dcf9a435b36d84ebc245e'),
    38701: (479, 66, 'df803d332e8fab00d78a2681ac65a9e4892d4b0ff62afe67cbc75f3de9e59714'),
    38767: (480, 81, 'ae9485d0fdadbb9b4ab18cdc75ded2051e5582f771738f9d993721285c78f25c'),
    38986: (483, 83, '1f6ec112602dab2ff50f7f313a4bde6160f39375c57a27fe2574f3caef911f10'),
    39069: (484, 82, 'c0c706638dba28799d1ae2de0cb98f7da66289d9a50cf9fff8d25a0b4a7abf6c'),
    39151: (485, 81, '5a8e16de9ee9dc1704df0f1d35e4da6d80f1eddfb409a56efdbfcb0c1dcba0e7'),
    39371: (488, 74, '65efe18563f0115cacc3b9a558c852ee842b18d7ae68527b65845c06b59f240b'),
    39445: (489, 91, '3718ba4bf2ac0fd6e309280f308b76469605868f33f90ca7742aca6861569b0a'),
    40156: (499, 80, 'cf2785b144dba1d5310f05b49df9224c7d54c1b4eb3843c6c6ce424e41ecb9e1'),
    40532: (503, 75, 'b4dbf5b74da80da3b2d51fbbaf8385761b3cd02fc4af3f4a819677350f1e9b43'),
    40607: (504, 76, 'b2d69a61c3b0d94f80a8fb9bed115a4ec0c1e16b48467a403a5e330e50aec517'),
    40683: (505, 80, 'ff53a8966bd064fd6bf3e8d3099347498c702c7843fb55ed0c4fc4c6c81793b1'),
    40763: (506, 78, '99fcbc2740242d4ceee744bc6b0d339b1251f77c8a719be26398e11248a6b6f6'),
    40841: (507, 77, 'c5541b3437a6c71949248710b1e6dba329284d518d83baa6498c9fcf8584ccf0'),
    40918: (508, 76, 'f3fd803995c86ec3cca523a042bdd08e06e6108603a65a162e0a0c11be29a743'),
    40994: (509, 61, 'd7c6c7cd6c0bd16981d28726f260f3d21703332e597ee6890e7ce1647331978a'),
    41055: (510, 59, '09cb898b60261eb672ecbb431aca44d9050084e5bdfcc72268c17604ce2219ae'),
    41114: (511, 62, 'f29c588501ef92f4dd1a8087dac09ec07930c1c62eb1e722705e3dd195ba9a67'),
    41963: (525, 97, 'bf92761179b8be34d1d88694fa0020c41e9259dd00e12fd8e27857261894e964'),
    42060: (526, 81, 'fb8b3d9b763f7ce179493762c4ffbc6c850a5fe17f13519c3cb741776fad7070'),
    42142: (527, 97, 'bf92761179b8be34d1d88694fa0020c41e9259dd00e12fd8e27857261894e964'),
    42239: (528, 88, '2ea0a7d9c0d8c077ba98bf9d4d4e0f413df65eb614c96bb82b906f39a28df479'),
    42327: (529, 87, '8330ea1ff1e0354b4ebb79617b7119c286f0957d0914977dbf4c6af3f8d30ec8'),
    42564: (532, 82, 'c9dbe6295ac5ff508e34f1b32e573cb8e462869838fb85eab758ca434861e997'),
    42646: (533, 76, '2413327e12547ad0f8a0c76a4e82b0a629a6aa60ec079132d59f8236ec1de111'),
    42722: (534, 91, '8425a27fbce5238e4e2d4080a7fbad78cc91d2970ed31c20d21ff52e6cfa16d5'),
    42813: (535, 75, '75a361d5c37260fb2a490f658ed0fe202cf39bd448400b97e5f84993fa37e67c'),
    42888: (536, 91, '293c43ae403ddfc79315d598c93e82a4333b1bbf1cbc45e7ebcfe7c2ec44e748'),
    42979: (537, 75, 'd8f981429f16c1852fb53c75faaf67890e90f4f160b0e9875e507f5d13c8fb89'),
    43054: (538, 78, '8da4c7b5213b2ed52a5d71ef73e813903054fe0d49a687aeb15221f4deb33d31'),
    43132: (539, 75, '082c685feb3c75ba82285139b30a915a3856ce2f64510d606dff8114a97481ec'),
    43207: (540, 84, '86bc93b54665515ae436ea7956f62caa88a01d64f7dbc96a4f910a4fe3f22b01'),
    48203: (606, 76, '82733293c9ae4fc36214a14e1c9dcce23ce8137be849484e05ad7b05fc0c6eb0'),
    48279: (607, 76, '47d97da8106bbd43c2486e416c85eb0b895f66274459521cc547c41da6047480'),
    48355: (608, 75, '4d039c3778ae6eb3fdf8eb522e89a6b42c9c7ae17badb189e885f717b97b6813'),
    48430: (609, 74, 'a8abd5fdfdad3b11513a5a5d4dbd5b96b6777d35f241324b89c06f6d205b73ad'),
    49770: (629, 69, '81d6d82e676380add547dab7e9a46d1750b3c95accae3439a8a1e59bd6bec6b8'),
    49839: (630, 66, 'd4281b7374dfba4e6b58bfcaf5c45a52b1842f69944c17d0abf297d69f7e723c'),
    49905: (631, 68, 'a33dde2554cec703516e444cf453565464190c084c4322d897dd3721f0fad384'),
    49973: (632, 69, '256d3595fe8de8c8eb41db11bb8e497bd596875cf600f2c913598dd3a07a7498'),
    50042: (633, 75, '6bef7f86aa84ed0d37a02df126eeb5ba89784f52f79f46b125d129a6f7212dcd'),
    50117: (634, 71, 'd4f75edbe872a52d7da9b4f44fc6d2bb8ecbaedbcf2815e97c64d0cac91c45cd'),
    50188: (635, 70, '08e9f2119a5934ec148ef7e644c7b01c942ca79a42f6d3f2c5b4f11efd535bd0'),
    50258: (636, 71, '590b742a72f962fce62cb575a1e00ec3a5d1a10bfa700ffdc544d581438d3cae'),
    50831: (644, 57, '433171bc2ae430e5d291aa0c973b93ca03c54b387fb2c187be7160c64d243043'),
    50888: (645, 56, 'a72f48d6e4d4db7eff5b5d270108c34c10d0e273de2e826dc8373854169bb4cc'),
    55633: (707, 75, '3bc5cb677cb984c5638fcc32b5735bd4e99f5f9e055cc15edb16a690dc8d5e9e'),
    55958: (711, 80, 'bf95d2d244d7fce3ef12d8abde3e8121a29c7f898ad18c500eb75095eb93882d'),
    56604: (719, 80, '7c53a8cdc7f35ec7aeb139e8d5d8b3f3cf6ba9246d3d1cf39e0fc02075a69486'),
    56797: (721, 70, 'bf3d9a79f3621ab93ade4019fe93254c852fc8c7e9e079050a302ddf15502420'),
    56940: (723, 79, '9aba7842e51144145d5f630cd6d53a2b3e9d62f2df6e32446c3ca95d8e7aa00a'),
    57356: (729, 61, '59ce2fb987f9c4bdbb65374bdf33ebe0fcbbcb48f284451071ff99f7ac73be85'),
    58315: (741, 74, '60b32a1e0ecb352e737ff3f6957b1851766566e69bbe5cff150367fe3a22c775'),
    61470: (793, 87, '023480c60c962772ac381848e2688fc231d56f936cd8002c0ed4dbfc13ed9044'),
    62057: (799, 60, 'ba372a77662ccea9ef208e2650cac2539e04b55e955e9b2b1ed670a643701072'),
    62722: (802, 72, '258e3ab80f709a145c807961b4b1012c586b4cb068dab682b5e0c513eab21772'),
    63057: (806, 74, '08d1e0aa42e176918d86d35bfda0e9885a550c31dc221ae408cf0c7f097990c4'),
    63876: (820, 67, '2c500989a363444fc8630b9c5718bc96b48e41b2484d0d4f1bf7453183021c07'),
    64637: (828, 62, 'cce850197a8dcd03418d91447f944fd06bdb5f3f2bba02388d867593a4877672'),
    65572: (843, 77, 'a2f1810146a5177fbe7f8ad14081f2b13a150dc5fcad32e4b74bf2c653a088cd'),
    67003: (861, 73, 'c28f4e7c2621245163b8aab6cbbd185777b2b8d26c16be19011ae0735d98965d'),
    68032: (879, 75, '3e66dee957c2784e4d4e5cc48b55b1ac3c615d0f6f0497ef41a294d2a2a118f3'),
    68107: (880, 76, '2a3fb5ca9405e4af66faade32f0e6ccff7a607c03304b699c4a714563b91d427'),
    68183: (881, 67, 'fde92f1ffe2e2ed148131104514352db42cf3fb2502978614eef65cbfec971d8'),
    68250: (882, 73, 'c1d1a79f0453e7050ad3dcf1001f6a925dafff83dd573c09adbe732a82ec0410'),
    68323: (883, 73, 'd07bdd635975af9fb89877d79ddc4897f5a63eed3d73623bcece486d025a8086'),
    68750: (887, 68, '6426ec7ed2a9e2a309dd72de1fe8a123b311cb1323f9f187369f2b33bf101543'),
    68818: (888, 101, '30e9ac79b2c8081a4d38d7795bb184f7aa277af8676ca38d653ea4206edf1700'),
    68919: (889, 77, 'bf5bac9615e6354f42640ea9c810efc43afdcbee7985297121242370cf6a983f'),
    68996: (890, 75, 'c5e6b5ad298a86b2c0759b95b74e7a30b538d6172b5c32d279e80b3dbe8731d2'),
}


BLACK = (25, 20, 29)
WHITE = (247, 245, 243)


def label(page, text, x, y, w, h, ink, *, rise=0, slant=0, weight=.15,
          shadow=None, outline=None, stretch=1.2, **style):
    """Put a line of ink in perspective on the original sign."""
    raw = cardtype.write(text, x, y, w, h, weight=weight, stretch=stretch, **style)
    points = Counter()
    for (u, v), amount in raw.items():
        dx = round(slant*(v-y)/h)
        dy, fraction = divmod(rise*(u-x), w)
        extra = (amount*fraction+w//2)//w
        if extra:
            points[u+dx, v+dy+1] += extra
        if extra < amount:
            points[u+dx, v+dy] += amount-extra
    if outline:
        for dx, dy in ((-1, 0), (1, 0), (0, 1), (0, -1)):
            page.stamp(points, outline, dx, dy)
    if shadow:
        page.stamp(points, *shadow)
    page.stamp(points, ink)


def small(page, text, x, y, width, ink, *, rise=0, vertical=False):
    """Seven-pixel type for the smallest placards."""
    pad = (width-lettering.measure(text, 1))//2
    if pad < 0:
        raise ValueError(f"Small sign too long: {text}")
    points = {}
    for u, v in lettering.pixels(text, 1):
        u += pad
        v += round(rise*u/width)
        a, b = (6-v, u) if vertical else (u, v)
        points[x+a, y+b] = 16
    page.stamp(points, ink)


def band(page, x, y, w, h, color, *, rise=0, slant=0):
    """Fill just the tilted strip under the old lettering."""
    index = page.shade(color)
    for v in range(h):
        dx = round(slant*v/h)
        for u in range(w):
            dy = round(rise*(u+dx)/w)
            page.buf[(y+v+dy)*page.width+x+u+dx] = index


def pets(page):
    # Keep the multicolored, white-edged lettering of the original.
    colors = ((228, 72, 37), (58, 181, 40), (38, 73, 178), (209, 132, 22))
    band(page, 100, 109, 139, 31, (188, 221, 241), rise=18)
    for j, (word, x, w) in enumerate((('Dog', 100, 32), ('&', 136, 14),
                                       ('Cat', 154, 31), ('Land', 192, 45))):
        label(page, word, x, 116+(x-100)*18//139, w, 17, colors[j],
              rise=round(w*18/139), outline=WHITE, weight=.155, spacing=4.3)


def chicken(page, rain):
    # Restore the green of the flag around the edge of the parasol.
    for y in range(142, 266):
        for x in range(18, 33):
            p = y*640+x
            r, g, b = page.palette[page.original[p]]
            if r > 90 and g > 95 and b < g+20:
                page.buf[p] = page.original[y*640+15+x%3]
    small(page, 'SPICY CHICKEN', 22, 173 if rain else 144, 90 if rain else 118, WHITE,
          vertical=True)
    paper = (236, 232, 231) if not rain else (208, 214, 223)
    red = (126, 16, 28)
    green = (22, 89, 37)
    # The hiring notice in the window.
    page.fill((416, 86, 470, 99), page.original[85*640+422])
    small(page, 'NOW HIRING', 413, 89, 60, BLACK)
    # Keep the meal and the English logo on the sidewalk board.
    band(page, 483, 196, 123, 58, paper, rise=10, slant=-7)
    page.fill((501, 196, 534, 202), paper)
    page.fill((573, 259, 594, 265), paper)
    band(page, 484, 203, 44, 19, green, rise=-3, slant=-2)
    label(page, 'HOT!', 486, 207, 38, 10, (255, 215, 77), rise=-3, weight=.19)
    label(page, 'Pepper Kick', 531, 206, 68, 10, green, rise=4, weight=.155)
    label(page, 'Spicy Combo', 479, 228, 119, 17, red, rise=10, slant=-2,
          weight=.163, tilt=.05, spacing=4.8)
    dy = -2 if rain else 0
    band(page, 465, 339+dy, 61, 26, paper, rise=16, slant=-3)
    small(page, 'FRIES', 465, 342+dy, 40, BLACK, rise=10)
    small(page, '+ DRINK', 464, 352+dy, 50, BLACK, rise=13)
    # Move the yen sign in front of the price.
    for y in range(357+dy, 387+dy):
        for x in range(531, 577):
            dx = x-554
            if (dx*2)**2+((y-375-dy)*4-dx)**2 < 50**2:
                page.buf[y*640+x] = page.shade((156, 19, 42))
    label(page, '580', 544, 367+dy, 30, 11, WHITE, rise=7, slant=-2, weight=.215)
    label(page, 'Y', 534, 364+dy, 10, 10, WHITE, rise=2, slant=-1, weight=.17)
    for r in (369, 371):
        band(page, 534, r+dy, 8, 1, WHITE, rise=1)


# Scene group school
def protect(page, *contours):
    """Restore each foreground silhouette, interpolating between scan lines."""
    for contour in contours:
        for (y, a, b), (stop, c, d) in zip(contour, contour[1:]):
            for row in range(y, stop):
                left = a+round((c-a)*(row-y)/(stop-y))
                right = b+round((d-b)*(row-y)/(stop-y))
                begin = row*page.width+left
                page.buf[begin:begin+right-left] = page.original[begin:begin+right-left]


def planetarium(page, students):
    for box in ((0, 134, 225, 176), (5, 187, 220, 208), (132, 235, 215, 258)):
        page.paper(box, (87, 178, 31, 7))
    label(page, 'Planetarium', 5, 140, 214, 24, (21, 23, 44), rise=4,
          weight=.17, stretch=1.32)
    label(page, 'Autumn Stars', 11, 189, 207, 15, (21, 23, 44), rise=1, spacing=6)
    label(page, 'Astronomy Club', 97, 237, 121, 12, (21, 23, 44), rise=-2)
    if students:
        # Three students chatting in front of the planetarium.
        protect(page, ((126, 51, 57), (130, 29, 64), (135, 24, 68), (143, 21, 68),
                       (152, 22, 61), (158, 24, 63), (163, 26, 59), (170, 26, 56),
                       (176, 27, 51), (182, 26, 56), (187, 23, 59), (196, 21, 65),
                       (204, 20, 65), (210, 22, 73)),
                ((161, 143, 162), (165, 138, 169), (174, 133, 172),
                 (191, 131, 166), (201, 133, 169), (211, 128, 170)),
                ((156, 193, 201), (160, 186, 212), (168, 181, 218),
                 (174, 180, 218), (188, 185, 218), (200, 181, 220), (211, 176, 226)),
                ((231, 125, 232), (261, 124, 233)))


def love_stars(page, visitors, empty):
    green = page.original[117*640+171]
    page.fill((79, 120, 148, 137), green)
    page.fill((113, 138, 231, 167), green)
    page.fill((106, 174, 224, 188), green)
    label(page, 'LOVE', 82, 122, 61, 11, WHITE, spacing=6)
    label(page, 'Horoscopes', 114, 142, 116, 17, (236, 194, 92), weight=.168)
    label(page, 'Are we a match?', 106, 176, 118, 10, (255, 170, 160))
    card = (183, 105, 130)
    page.fill((298, 129, 369, 244), card)
    label(page, 'Love Match', 298, 132, 71, 10, BLACK)
    for j, t in enumerate(('Couples and', 'crushes', 'welcome!', 'Enter both', 'birthdays',
                           'and see what', 'the stars', 'say!')):
        small(page, t, 297, 151+10*j+(j >= 3)*4, 73, BLACK)
    if visitors:
        protect(page, ((136, 207, 217), (140, 198, 222), (146, 192, 225), (156, 190, 226),
                       (167, 194, 220), (174, 197, 217), (179, 183, 226),
                       (188, 178, 226), (191, 178, 226)))
    if not empty:
        protect(page, ((226, 316, 330), (230, 308, 337), (239, 279, 346), (247, 280, 348)))


def aikido(page):
    # Keep the calligrapher's three characters. Caption the scroll
    # in the empty space below the brushwork.
    label(page, 'Aikido', 557, 240, 37, 11, (49, 34, 27), weight=.115, contrast=.28,
          tilt=.065, spacing=4.0)


# Scene group support
def science_demo(page, i):
    # Alternate shots of the same rooftop sign as the two from the
    # school festival, with and without the students standing in front.
    import signs
    signs.science(page, robots=i >= 505, empty=i in (504, 508))


# Scene group turn
def sideways(page, text, x, y, w, h, ink, *, down=False, shadow=None, lean=0, **style):
    """Rotate the type, keeping the lettering inside a narrow vertical panel."""
    points = cardtype.write(text, 0, 0, h, w, **style)
    if down:
        marks = {(x+w-1-v+round(u*lean/h), y+u): d for (u, v), d in points.items()}
    else:
        marks = {(x+v+round((h-u)*lean/h), y+h-1-u): d for (u, v), d in points.items()}
    if shadow:
        page.stamp(marks, *shadow)
    page.stamp(marks, ink)


def exchange(page, shift):
    # The wide pan and the close shot share the poster at different x positions.
    # Don't paint over the feather or the portrait at the right of the blue bar.
    x = 90+shift
    blue = (66, 117, 224)
    navy = (36, 74, 153)
    page.fill((x+2, 2, x+73, 351), blue)
    page.fill((x+71, 147, x+91, 348), blue)
    sideways(page, 'STUDY ABROAD', x+10, 6, 34, 341, WHITE, weight=.149, spacing=5.2,
             contrast=.07, shadow=(navy, 2, 2))
    sideways(page, 'Student Exchange', x+52, 10, 12, 332, WHITE, weight=.137,
             stretch=1.6, spacing=6)
    sideways(page, 'Hinomoto Study Group', x+71, 153, 7, 193, WHITE, stretch=1.36)
    sideways(page, 'City of Moegino', x+81, 153, 7, 193, WHITE, stretch=1.6)
    page.paper((x+244, 0, x+271, 156), (x+269, 0, 4, 156))
    sideways(page, 'Ignite your future!', x+249, 4, 12, 148, WHITE, down=True,
             weight=.142, shadow=(navy, 1, 1))
    band(page, x+96, 274, 137, 13, navy, rise=-5)
    small(page, 'Now taking applications', x+96, 277, 137, WHITE, rise=-5)


def exam(page, hiring):
    if hiring:
        page.paper((543, 142, 588, 357), (536, 140, 6, 53))
        sideways(page, 'Hiring Test', 552, 141, 30, 215, BLACK, down=True,
                 weight=.154, contrast=.17, spacing=6, lean=-2)
    else:
        page.paper((76, 133, 131, 351), (70, 140, 9, 38))
        sideways(page, 'Entrance Exam', 86, 133, 30, 218, BLACK, down=True,
                 weight=.144, contrast=.18, spacing=5.6)
        page.paper((307, 201, 338, 323), (301, 213, 6, 31))
        for i, line in enumerate(('Exam candidates', 'Please check in', 'on your right.')):
            sideways(page, line, 329-10*i, 202, 7, 120, (55, 61, 82), down=True,
                     weight=.119, stretch=1.29)


def hospital(page):
    # Reconstruct the sunlit lintel and its gradient behind the raised letters.
    for x in range(110, 381):
        for y in range(34+(x-34)//48, 60+(x-34)//48):
            right = page.original[y*640+387+x%43]
            left = page.original[(y-(x-70)//48)*640+55+x%51]
            page.buf[y*640+x] = page.mix(left, right, round((x-110)*16/270))
    label(page, 'Moegino General Hospital', 73, 39, 342, 16, (249, 237, 210),
          rise=6, weight=.132, spacing=5.5, shadow=((55, 35, 53), 2, 2))


def outpatients(page):
    for box, ink in (((378, 23, 442, 43), (5, 16, 25)),
                     ((324, 71, 370, 89), (5, 45, 57)),
                     ((147, 92, 260, 108), (6, 54, 65))):
        page.fill(box, ink)
    small(page, 'Outpatient', 378, 24, 64, WHITE)
    small(page, 'Desk', 378, 34, 64, WHITE)
    small(page, 'Billing', 324, 72, 46, WHITE)
    small(page, 'Pharmacy', 323, 81, 48, WHITE)
    # Tiny lists of departments. Keep the legible headings.
    small(page, 'Medicine - Surgery', 147, 93, 113, (221, 217, 189))
    small(page, 'Specialty Clinics', 147, 101, 113, (221, 217, 189))




# Scene group field
def hospital_night(page):
    # A two-screen pan. The first view only shows the start of the large
    # name on the upper wall. Its top runs off the screen.
    for x in range(528, 629):
        for y in range(max(0, 42-(x-531)), max(0, 107-(x-531))):
            start = page.original[(y%3+20)*1280+531+x%3]
            end = page.original[(103+y%6)*1280+x]
            page.buf[y*1280+x] = page.mix(start, end, min(16, max(0, (x+y-566)//4)))
    letters = cardtype.write('Moegino', 0, 0, 94, 23, weight=.14, contrast=.17)
    clip = {(534+x, 57+y-x): v for (x, y), v in letters.items() if 57+y >= x}
    page.stamp(clip, (15, 32, 56), 3, 2)
    page.stamp(clip, (170, 180, 203))
    for x in range(751, 1025):
        for y in range(36+(x-738)//93, 63+(x-738)//93):
            t = page.original[y*1280+724+x%18]
            u = page.original[(y-1)*1280+1034+x%34]
            page.buf[y*1280+x] = page.mix(t, u, (x-751)//17)
    label(page, 'Moegino General Hospital', 719, 41, 338, 16, (186, 193, 205),
          rise=3, weight=.132, spacing=5.5, shadow=((20, 31, 52), 2, 2))


def school_gate(page, i):
    night = i in (532, 806)
    rain = i in (534, 536, 540)
    x = 521 if i == 532 else 515 if rain or i == 806 else 512
    page.paper((x, 191, x+66, 208), (x, 190, 66, 2))
    shade = (99, 121, 127) if night else (215, 223, 231)
    label(page, 'Moegino High', x-1, 194, 67, 9, shade, weight=.125)


def ranch(page):
    for x in range(483, 578):
        for y in range(51, 107):
            a = page.original[(45+y%6)*640+x]
            b = page.original[(110+y%5)*640+x]
            page.buf[y*640+x] = page.mix(a, b, (y-50)*16//56)
    for t, y, h in (('Welcome', 55, 14), ('to the Ranch', 83, 12)):
        label(page, t, 484, y, 90, h, (127, 62, 21), weight=.17, rise=2,
              shadow=((224, 178, 55), 1, 1))


def track(page):
    page.paper((181, 59, 403, 91), (171, 61, 9, 24))
    label(page, 'Inter-High Track & Field', 170, 65, 241, 16, (29, 31, 42),
          weight=.145, rise=4, spacing=5.2)


def cheers(page):
    paper, red = (242, 241, 239), (175, 28, 35)
    page.fill((0, 60, 154, 103), paper)
    page.fill((53, 100, 146, 110), paper)
    label(page, 'Go for', 0, 69, 67, 19, BLACK, weight=.148, tilt=.127, bounce=1)
    label(page, 'GOLD!!', 68, 67, 85, 20, red, tilt=.127, weight=.16, bounce=2,
          shadow=(BLACK, 1, 1))
    small(page, 'Moegino Aikido', 55, 99, 91, BLACK)
    band(page, 551, 69, 89, 38, paper, rise=-5)
    label(page, 'WIN!', 552, 79, 85, 24, red, rise=-5, tilt=.17, weight=.17,
          shadow=(BLACK, 2, 1), spacing=6.0)




# Scene group town
def dome(page, i):
    rain = i in (197, 199, 201)
    start = 59 if rain else 55
    for x in range(start, start+133):
        top = 93-round((x-start)*4/133)
        left, right = ((60, 92, 123), (18, 50, 90)) if rain else ((103, 164, 219), (29, 93, 157))
        for y in range(top, top+19):
            # Leave the cap of snow at the edge of the eaves.
            if i == 202 and y < top+3 and min(page.palette[page.original[640*y+x]]) > 160:
                continue
            color = tuple(a+(b-a)*(x-start)//132 for a, b in zip(left, right))
            page.buf[640*y+x] = page.shade(color)
    white = (188, 193, 193) if rain else (246, 241, 218)
    label(page, 'Moegino Planetarium', start+1, 96, 131, 11, white, rise=-4,
          weight=.129, shadow=((17, 47, 76), 1, 1))


def bowl(page, i):
    rain = i in (241, 243)
    for x in range(141, 263):
        y0 = 95-round((x-143)*.386)
        for y in range(y0-30, y0+2):
            # The letters stand on the roof, with clear sky between them.
            if y >= y0-4:
                value = page.original[(44+y-y0)*640+272]
            else:
                value = page.original[min(62, y)*640+158+(x+y*3)%9]
            page.buf[y*640+x] = value
    ink = (121, 126, 71) if rain else (245, 207, 115)
    dark = (9, 17, 42)
    for dx in range(3, 0, -1):
        label(page, 'Moegino Bowl', 144+dx, 74-dx//2, 115, 14, dark, rise=-44, weight=.199)
    label(page, 'Moegino Bowl', 144, 74, 115, 14, ink, rise=-44, weight=.172)
    if i == 244:
        for x, w in ((146, 12), (171, 9), (189, 4), (202, 8), (225, 11), (244, 10)):
            top = 73-round((x-144)*.386) + (4 if x in (171, 189, 202, 244) else 0)
            band(page, x, top, w, 2, (237, 244, 248), rise=-round(w*.386))


def aqua(page):
    # Keep the two sea lions, the striped paper and the oval at top right.
    page.fill((318, 153, 461, 208), (231, 235, 228))
    for y in (169, 192):
        for v in range(0, 9, 3):
            band(page, 318, y+v, 142, 1, (215, 151, 72), rise=2)
    label(page, 'Big thrills!', 320, 157, 72, 11, (57, 100, 196),
          outline=(250, 227, 117), tilt=.07, weight=.163)
    protect(page, ((160, 413, 440), (163, 404, 448),
                   (168, 398, 453), (174, 404, 449), (178, 413, 444)))
    page.fill((405, 161, 448, 174), (208, 28, 20))
    label(page, 'Big fun!', 406, 163, 41, 8, WHITE, weight=.147)
    label(page, 'Sea Lion', 320, 181, 74, 16, (221, 235, 154), outline=(33, 127, 73),
          tilt=.06, rise=4, weight=.192)
    label(page, 'Show', 400, 182, 58, 15, (81, 150, 212), outline=(44, 68, 141),
          tilt=.06, weight=.185)
    page.fill((357, 208, 396, 212), (231, 235, 228))
    page.fill((348, 222, 414, 234), (234, 237, 226))
    small(page, 'Splash zone', 348, 223, 66, (56, 152, 65), rise=1)


def station(page, snow):
    paper = (237, 242, 243)
    band(page, 281, 72, 63, 26, paper, rise=-4)
    page.fill((285, 90, 337, 100), paper)
    label(page, 'Mt. Bakuretsu', 282, 78, 61, 9, (34, 25, 29), rise=-4, weight=.133)
    small(page, 'Station', 285, 90, 54, (29, 43, 54), rise=-3)
    if snow:
        for x in range(281, 344):
            for y in range(65, 102):
                p = 640*y+x
                r, g, b = page.palette[page.original[p]]
                if b-r > 6 and b >= 177 and (y < 72+(345-x)//9 or y > 97-(x-280)//12):
                    page.buf[p] = page.original[p]




# Scene group shops
def sale(page):
    green, red = (43, 95, 78), (194, 36, 49)
    paper = (236, 233, 221)
    page.fill((51, 80, 134, 89), (87, 118, 89))
    small(page, 'SPECIAL', 51, 81, 83, WHITE)
    page.fill((52, 111, 133, 126), paper)
    label(page, 'Designer Bags', 54, 114, 77, 8, red, weight=.153)
    page.fill((52, 149, 133, 156), paper)
    small(page, 'BAGS & PURSES', 52, 149, 81, (81, 84, 80))
    blue = (65, 147, 195)
    page.fill((271, 90, 473, 117), blue)
    page.fill((274, 93, 304, 114), red)
    small(page, 'HOT', 274, 95, 30, WHITE)
    small(page, 'BUY', 274, 105, 30, WHITE)
    label(page, 'MEGA SALE', 310, 96, 159, 14, red, outline=WHITE,
          spacing=6.8, stretch=1.37, weight=.196)
    page.fill((336, 126, 466, 142), (207, 139, 128))
    label(page, 'Top brands galore!', 339, 127, 124, 9, BLACK, weight=.144)
    page.fill((281, 150, 310, 169), paper)
    small(page, 'PLUS', 281, 151, 29, red)
    small(page, 'SIZE', 281, 160, 29, red)
    page.fill((502, 121, 544, 156), paper)
    small(page, 'Watches', 502, 124, 42, green)
    small(page, '& Gems', 502, 133, 42, green)
    small(page, 'SAVE!', 502, 147, 42, red)


def bells(page):
    red = (180, 7, 29)
    band(page, 432, 48, 89, 61, red, rise=-21)
    page.fill((453, 54, 520, 103), red)
    page.fill((432, 98, 461, 107), red)
    for text, top in (('Big on size!', 56), ('Big on taste!', 68)):
        label(page, text, 433, top, 86, 9, (255, 203, 98), rise=-18, weight=.147)
    label(page, "Big Bell's Burger", 434, 85, 86, 12, WHITE, rise=-17,
          weight=.15, spacing=5.3)
    # Second poster by the door and the heading of the job notice.
    band(page, 195, 103, 30, 40, red, rise=-7)
    page.fill((208, 106, 224, 139), red)
    for text, top, ink in (('BIG', 105, BLACK), ('BELL', 117, WHITE), ('BURGER', 130, WHITE)):
        label(page, text, 195, top, 30, 8, ink, rise=-6, weight=.147)
    band(page, 155, 112, 28, 34, (241, 231, 221), rise=-6)
    for text, y in (('NOW', 113), ('HIRING', 125)):
        label(page, text, 156, y, 26, 8, BLACK, rise=-5, weight=.161)


def candy(page, evening):
    # Rebuild the folds between the pole and the hem of the candy banner.
    colors = ((105, 138, 163), (130, 164, 183)) if evening else (
        (139, 184, 211), (163, 204, 225))
    for y in range(116, 448):
        left = 523+round((y-120)*.126)
        for x in range(left, min(640, left+76)):
            u = (x-left-y//21)%29
            a, b = colors
            page.buf[y*640+x] = page.mix(page.shade(a), page.shade(b), min(u, 29-u))
    ink = (192, 201, 204) if evening else WHITE
    shade = (76, 116, 147) if evening else (103, 154, 186)
    sideways(page, 'Electric', 568, 146, 21, 245, ink, down=True, lean=31, tilt=.08,
             weight=.139, spacing=5, contrast=.32, stretch=1.3, shadow=(shade, 1, 1))
    sideways(page, 'Syrup Candy', 539, 133, 24, 298, ink, down=True, lean=37,
             weight=.128, contrast=.29, tilt=.076, spacing=5, stretch=1.2,
             shadow=(shade, 1, 1))


# Scene group festival
def stalls(page):
    # Keep the lanterns, wooden frames and folds on the bottom hems.
    for x, end, left, right, low, high, ink in (
            (378, 488, 119, 87, 153, 137, (237, 204, 88)),
            (309, 369, 142, 121, 165, 155, (181, 39, 38)),
            (30, 76, 138, 156, 154, 168, (225, 182, 49))):
        for u in range(x, end):
            y = left+round((right-left)*(u-x)/(end-x))
            stop = low+round((high-low)*(u-x)/(end-x))
            for v in range(y, stop):
                page.buf[v*640+u] = page.shade(ink)
    band(page, 271, 152, 33, 15, (197, 155, 54), rise=-8)
    label(page, 'Snacks', 271, 153, 32, 8, BLACK, rise=-8, weight=.15)
    label(page, 'Okonomiyaki', 381, 125, 102, 16, BLACK, rise=-25, weight=.16,
          tilt=.066, contrast=.11, bounce=1)
    label(page, 'Yakisoba', 310, 147, 57, 12, BLACK, rise=-17, weight=.164, tilt=.078)
    label(page, 'Candy', 31, 140, 20, 7, BLACK, rise=8, weight=.135)
    label(page, 'Apples', 54, 149, 21, 7, BLACK, rise=9, weight=.135)


def shrine(page):
    # Caption the stone beside the original vertical calligraphy.
    sideways(page, 'Moegino Shrine', 89, 109, 8, 84, (86, 75, 97), down=True,
             shadow=(WHITE, 1, 1))
    for x, top, bottom, color, name in (
            (133, 116, 198, (219, 167, 71), 'Moegino Shrine'),
            (148, 122, 197, (120, 98, 147), 'Mikoshi Fest'),
            (429, 131, 208, (66, 111, 136), 'Moegino Shrine'),
            (450, 122, 200, (244, 241, 231), 'Mikoshi Fest')):
        w = 10 if x == 148 else 13
        page.fill((x, top, x+w, bottom), color)
        sideways(page, name, x+(w-8)//2, top+1, 8, bottom-top-2, BLACK,
                 down=True, weight=.16)
    page.fill((484, 149, 557, 165), (147, 21, 29))
    label(page, 'Takoyaki', 486, 151, 69, 9, (245, 174, 41), weight=.176,
          outline=(45, 15, 25))
    page.fill((576, 156, 583, 169), (46, 108, 132))
    page.fill((596, 154, 625, 170), (46, 108, 132))
    page.fill((627, 154, 640, 171), (46, 108, 132))
    label(page, 'Shaved', 596, 154, 28, 7, WHITE, weight=.148)
    label(page, 'Ice', 598, 163, 24, 7, WHITE, weight=.151)


def fortunes(page):
    for x in range(236, 421):
        t = x-236
        top = 74+round(t*23/185)
        bottom = 110+round(t*16/185)
        for y in range(top, bottom):
            ink = page.mix(page.shade((59, 55, 68)), page.shade((164, 165, 164)),
                           (y-top)*16//(bottom-top))
            page.buf[640*y+x] = ink
    label(page, 'Fortunes & Charms', 240, 82, 178, 17, (19, 14, 26),
          rise=20, contrast=.24, weight=.123, tilt=.079, bounce=1)


def demo(page):
    # The retail disc still contains an end card for the 2001 demo.
    # Sample matching rows of the pink paper to preserve the vignette.
    for y in range(58, 381):
        t = min(16, (y-58)//4) if y < 225 else max(0, min(16, (380-y)//6))
        src = 22+y%23 if y < 225 else 381+y%23
        p = (228+y%23)*640
        for x in range(67, 584):
            page.buf[y*640+x] = page.mix(page.original[src*640+x], page.original[p+x], t)
    for t, y, w, h in (('Thanks for playing the demo!', 80, 490, 25),
                        ('The story continues', 139, 422, 23),
                        ('in the full game.', 180, 401, 23),
                        ('Coming December 20, 2001', 272, 507, 27),
                        ('This winter, we meet...', 339, 445, 24)):
        label(page, t, 320-w//2, y, w, h, (235, 74, 127), weight=.115, stretch=1.02,
              shadow=((227, 174, 189), 3, 3))




# Scene group chime
def fancy(page):
    # The characters advertise Magical Girl Fancy Chime. Clear the old
    # letter shapes from the stage wall, preserving the performers below.
    for y in range(191, 294):
        if y < 203:
            left = 288
        elif y < 281:
            left = 192
        else:
            left = 293
        src = 171 if y < 277 else 280
        right = 399 if y < 231 or y > 281 else 389
        page.paper((left, y, right, y+1), (src, y, 11, 1))
        if y >= 268:
            for x in range(293, 384):
                page.buf[y*640+x] = page.original[(296+y%5)*640+x]
    # Rebuild the yellow cutout and its blue offset, just behind the bell.
    for dx, dy, color in ((4, 1, (21, 48, 94)), (0, 0, (224, 213, 72))):
        for x in range(194, 387):
            cap = 205-max(0, (x-281)//11)+max(0, (209-x)//2, (x-365)//2)
            bottom = 274-(x-201)//19+max(0, 8-abs(x-273)//2)
            top = max(0, 7-min(abs(x-i) for i in (209, 241, 281, 306, 344, 369))//2)
            if x > 290:
                cap -= top
            bottom -= max(0, (211-x)//2, (x-363)//2)
            page.fill((x+dx, cap+dy, x+dx+1, bottom+dy), color)
    label(page, 'Magical Girl', 205, 211, 77, 11, WHITE, weight=.145,
          outline=(218, 130, 29), tilt=.132, bounce=.59)
    label(page, 'Fancy', 201, 235, 81, 24, (174, 215, 243), rise=-5, weight=.19,
          tilt=.11, bounce=1, shadow=((33, 46, 91), 2, 2), outline=(69, 97, 162))
    label(page, 'Chime', 286, 214, 86, 34, (233, 142, 168), weight=.132, tilt=.144,
          bounce=1.4, shadow=((183, 70, 57), 2, 2), outline=WHITE)
    # Retain the small wings, the halo and the original bell illustration.
    protect(page, ((198, 187, 204), (204, 186, 203), (214, 191, 205)),
            ((201, 287, 291), (204, 284, 297), (211, 282, 298), (215, 281, 288)),
            ((227, 387, 418), (230, 377, 420), (234, 373, 423),
             (239, 371, 425), (250, 372, 427), (260, 377, 433),
             (269, 384, 441), (274, 386, 444), (281, 384, 445),
             (287, 384, 446), (295, 392, 445)))


# Scene group rides
def wheel(page):
    # Keep both price fields behind the customers as in the original.
    page.paper((35, 178, 108, 198), (34, 175, 36, 3))
    label(page, 'Ferris Wheel', 36, 182, 70, 12, (105, 135, 177),
          weight=.133, spacing=3.6, align=0)
    page.paper((35, 204, 108, 222), (35, 222, 10, 3))
    label(page, 'Adult', 35, 205, 20, 6, (180, 142, 186), weight=.151)
    label(page, 'Child', 35, 214, 20, 6, (180, 142, 186), weight=.151)
    label(page, 'ticket', 58, 205, 22, 6, (173, 139, 184), weight=.14)
    label(page, 'ticket', 58, 214, 22, 6, (173, 139, 184), weight=.14)
    protect(page, ((178, 78, 97), (182, 77, 98), (185, 80, 98),
                   (187, 86, 98), (194, 84, 100), (198, 82, 99)),
            ((203, 75, 101), (209, 74, 102), (216, 73, 102), (222, 72, 102)),
            ((213, 53, 54), (215, 51, 57), (219, 47, 61), (222, 46, 63)))


def rangers(page):
    # Keep the birds over the sunset. The stage sign is foreshortened
    # on the left and recedes downwards to the right.
    paper = page.original[201*640+213]
    for y in range(211, 292):
        left = 245 if y < 226 else max(178, 176+(y-261)*2)
        right = 373 if y < 226 else min(457, 465-max(y-276, 0)*3)
        if y >= 278:
            left = max(left, 182+(y-278)*13)
        page.fill((left, y, right, y+1), paper)
        if y < 245:
            for x in range(230, 397):
                if (x-305)**2*12+(y-233)**2*39 < 12*4489:
                    tint = (230, 180+max(0, 45-abs(x-299)), 44)
                    page.buf[y*640+x] = page.shade(tint)
    # The blue strapline sits across the disc of the sun. The red
    # letters cast a deep, converging shadow towards the stage floor.
    label(page, 'YOUTH SQUAD', 242, 214, 128, 13, (26, 48, 102),
          weight=.178, tilt=.14, rise=2, shadow=((250, 225, 110), 1, -1))
    face = Counter()
    raw = cardtype.write('HEARTBREAK RANGERS', 182, 235, 270, 22, weight=.172,
                         tilt=.13, spacing=6, contrast=.07)
    for (x, y), value in raw.items():
        fall, rest = divmod((x-182)*7, 270)
        d = (value*rest+135)//270
        face[x, y+fall] += value-d
        face[x, y+fall+1] += d
    for k in range(16, 0, -1):
        color = ((39, 18, 23) if k > 7 else (93, 20, 16) if k > 2 else (143, 74, 9))
        points = {(x+round((311-x)*k/169), y+k): v for (x, y), v in face.items() if v}
        page.stamp(points, color)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        page.stamp(face, (107, 44, 14), dx, dy)
    for (x, y), value in face.items():
        p = y*640+x
        k = y-235-(x-182)*7//270
        glint = max(0, 90-abs(x-310-2*k))
        red = (246, 69, 48) if k < 10 else (210, 39, 33)
        ink = page.shade((red[0], red[1]+glint*2, red[2]+glint))
        page.buf[p] = page.mix(page.buf[p], ink, min(16, value))
    protect(page, ((280, 292, 296), (283, 290, 298), (287, 289, 301), (292, 285, 303)),
            ((284, 266, 270), (287, 264, 272), (292, 261, 274)),
            ((288, 358, 366), (292, 357, 366)))


# Scene group outings
def crepes(page):
    # Keep the heart and the purple stripe on the front of the stall.
    for y in range(102, 138):
        for x in range(439, 595):
            if y < 135 or x < 500:
                col = 552 if y < 135 else 479
                page.buf[y*640+x] = page.original[y*640+col]
    label(page, 'CREPES', 443, 107, 148, 24, (249, 232, 191),
          outline=(75, 68, 82), shadow=((132, 112, 122), -1, 1),
          weight=.21, tilt=.065, bounce=1, stretch=1.3, spacing=6.6)


def rink(page, i):
    # The sign disappears over the top of the screen. Fit the English
    # into the visible span and retain the snow along the bottom edge.
    ink = (69, 36, 40) if i == 246 else (136, 48, 105)
    base = (235, 234, 226)
    dx = 6 if i == 246 else 0
    for x in range(245+dx, 516+dx):
        top = 12-(x-245-dx)*28//240
        bottom = 41-(x-251)*36//270 if i == 246 else 43-(x-245)*32//270
        for y in range(max(0, top), bottom):
            p = 640*y+x
            r, g, b = page.palette[page.original[p]]
            if i == 246:
                # The rain shadow covers the right side of the board.
                q = min(16, max(0, (x-326)//5))
                page.buf[p] = page.mix(page.shade((181, 195, 198)),
                                       page.shade((162, 181, 186)), q)
            elif r+g+b < 647 or r > g+8:
                page.buf[p] = page.shade(base)
    raw = cardtype.write('Shin-Moegino Ice Rink', 252+dx, 20 if i == 246 else 21, 210, 13,
                         weight=.162, spacing=5.1, stretch=1.3)
    points = Counter()
    for (x, y), value in raw.items():
        fall, r = divmod((x-252-dx)*19, 210)
        d = (value*r+105)//210
        if y >= fall:
            points[x, y-fall] += value-d
        if y > fall:
            points[x, y-fall-1] += d
    page.stamp(points, ink)


def fairground(page):
    # English directions above the original romanized place names.
    band(page, 485, 12, 41, 12, (154, 14, 140), rise=-1)
    label(page, 'PLAZA', 486, 14, 39, 9, (255, 186, 196), rise=-1, weight=.164)
    band(page, 500, 58, 62, 11, (221, 197, 26), rise=-13)
    label(page, 'Ferris Wheel', 501, 59, 60, 8, (111, 37, 85), weight=.17, rise=-13,
          spacing=3.9)


def offering(page):
    # Keep the two characters carved on either side of the wooden box.
    # Engrave the meaning on the lip below the prayer tablet.
    label(page, 'OFFERINGS', 280, 407, 100, 9, (83, 54, 52),
          spacing=7, weight=.159, shadow=((218, 186, 142), 0, 1))


# Scene group snacks
def delicacies(page):
    # Pink sign on the hanging rail at the back of the food hall.
    red = (168, 36, 57)
    page.paper((497, 52, 552, 74), (500, 50, 43, 7))
    label(page, 'A Taste to', 498, 53, 52, 7, red, spacing=4, weight=.14)
    label(page, 'Treasure', 498, 63, 52, 8, red, spacing=4, weight=.15)


def coffee(page):
    # Blue heading on the menu. Leave the balloons, tiny print and
    # the steam rising from the coffee cup in front of them intact.
    page.paper((551, 95, 593, 125), (594, 91, 13, 19))
    label(page, 'Cafe', 552, 105, 40, 15, (125, 109, 213), weight=.146,
          spacing=4, rise=-5, contrast=.21)


def harajuku(page):
    # The top of the fortune teller's sign is beyond the edge of the shot.
    page.fill((488, 0, 514, 64), (235, 234, 232))
    sideways(page, 'Fortunes', 496, 2, 11, 60, (64, 54, 66),
             down=True, weight=.15, contrast=.22, spacing=4.6)


# Scene group network
def electric_town(page, i):
    # The radio shop's station branch and the corner of Network Trading.
    # The lettering on the light box dims in the two rainy shots.
    rain = i in (220, 221)
    left = 17
    wall = (96, 25, 54) if rain else (132, 13, 36)
    gold = (226, 170, 83) if rain else (249, 199, 87)
    page.fill((17, 1, 34, 79), wall)
    small(page, 'Tokyo Wireless', 27, 1, 77, gold, vertical=True)
    small(page, 'Station Branch', 17, 1, 77, gold, vertical=True)

    # Each side of the corner repeats the same store name. Keep the
    # narrow ridge of snow above the lettering in the winter shots.
    shade = (75, 107, 162) if rain else (137, 191, 229)
    ink = (244, 248, 249)
    for x in range(535, 587):
        y0 = 97-round(14*(x-535)/52)
        for y in range(y0, y0+15):
            page.buf[y*640+x] = page.shade(shade)
    small(page, 'NETWORK', 536, 97, 50, ink, rise=-14)
    small(page, 'TRADING', 536, 105, 50, (27, 53, 98) if not rain else ink, rise=-14)
    page.fill((589, 85, 640, 104), (21, 53, 106) if rain else (52, 129, 200))
    label(page, 'Network', 589, 90, 50, 10, ink, weight=.14, stretch=1.2)


# Scene group road
def hilltop_arrow(page, i):
    # The road home uses five smaller signs than the one at the park.
    # Leave the pointed end, pole and the edge against the sky untouched.
    night = i in (525, 527)
    if night:
        x, y = 85, 148
        dark = (8, 23, 41)
    elif i == 526:
        x, y = 88, 145
        dark = (104, 52, 27)
    else:
        x, y = (85 if i == 528 else 87), 147
        dark = (43, 52, 76)
    for v in range(y, y+(14 if i in (526, 529) else 15)):
        j = v*640+x
        for u in range(49):
            page.buf[j+u] = page.original[j-1-u%4]
    label(page, 'Hilltop Park', x-3, y+1, 54, 9, dark, weight=.148, spacing=4.6, stretch=1.04)


# Scene group house
def doorplate(page, i):
    """The two smallest family nameplates share a five-pixel alphabet."""
    letters = {
        'A': ('010', '101', '111', '101', '101'),
        'I': ('1',)*5,
        'K': ('101', '101', '110', '101', '101'),
        'W': ('10001', '10001', '10101', '10101', '01010'),
        'Z': ('111', '001', '010', '100', '111'),
    }
    if i <= 455:
        name = 'KAWAI'
        fill = ((142, 110, 138), (105, 126, 149), (72, 86, 111))[i-453]
        ink = ((37, 38, 53), (24, 39, 41), (7, 11, 24))[i-453]
        # Widen the plate over the brick, leaving the intercom and mail slot.
        band(page, 175, 216, 23, 13, (24, 20, 32))
        band(page, 176, 215, 21, 11, fill)
        x, y = 177, 218
    else:
        name = 'AIZAWA'
        fill = ((109, 92, 114), (81, 103, 132), (59, 79, 111))[i-466]
        ink = (12, 13, 23)
        x, y = 90, 219
        band(page, 89, 216, 25, 10, fill)
    for ch in name:
        for v, bits in enumerate(letters[ch]):
            for u, bit in enumerate(bits):
                if bit == '1':
                    page.buf[640*(v+y)+x+u] = page.shade(ink)
        x += len(letters[ch][0])+1


def home(page, i):
    if i <= 450 or i == 741:
        if i == 741:
            fill, ink = (40, 46, 68), (1, 4, 13)
        else:
            fill = ((180, 178, 151), (187, 172, 141), (86, 107, 130))[i-448]
            ink = ((47, 58, 37), (66, 40, 38), (12, 26, 38))[i-448]
        band(page, 557, 217, 27, 14, fill)
        label(page, 'Makihara', 552 + (i != 448), 219, 38, 9, ink, weight=.132)
    elif i <= 468 or i == 802:
        doorplate(page, 467 if i == 802 else i)
    elif i <= 476:
        # A vertical cedar sign. Use the clear strips down each side for the wood.
        for v in range(116, 282):
            start = v*640+105
            for u in range(41):
                page.buf[start+u] = page.original[start+(-1-u%2 if u < 25 else 42+u%3)]
        sideways(page, 'TACHIBANA', 128, 112, 17, 169, (22, 16, 13), down=True,
                 stretch=1.14, weight=.135, contrast=.22)
        sideways(page, 'BREWERY', 108, 112, 15, 169, (22, 16, 13), down=True,
                 stretch=1.17, weight=.125, contrast=.19)
    elif i <= 480 or i == 843:
        # Keep MOEGINO, already in English, and the gleam at upper left.
        ink = (205, 182, 192) if i == 479 else (132, 146, 161)
        for v in range(179, 186):
            for u in range(43, 125):
                page.buf[640*v+u] = page.original[640*178+u]
        label(page, 'Monthly Apts.', 51, 180, 74, 5, ink, stretch=1.6)
    elif i <= 485 or i == 861:
        # Match the sheen across the metal by blending the unlettered edges.
        for v in range(208, 224):
            for u in range(64, 97):
                a = page.palette[page.original[640*207+u]]
                b = page.palette[page.original[640*224+u]]
                c = tuple((p*(224-v)+q*(v-207))//17 for p, q in zip(a, b))
                page.buf[640*v+u] = page.shade(c)
        ink = (255, 224, 203) if i not in (484, 861) else (102, 116, 127)
        label(page, 'Watarai', 62, 210, 37, 10, ink, shadow=((65, 39, 45), 0, 1))
    else:
        delta = 3 if i == 489 else 0
        fill = (172, 186, 195) if i == 488 else (110, 126, 152)
        band(page, 59+delta, 178-delta//3, 34, 14, fill)
        label(page, 'Izumi', 57+delta, 180-delta//3, 38, 10, BLACK, weight=.14)


# Scene group telescope
def telescope(page):
    # The four festival views share a slightly sloping sign.
    band(page, 339, 107, 86, 31, (246, 242, 220), rise=-3)
    label(page, 'Telescope Exhibit', 339, 110, 87, 10, BLACK, weight=.145, rise=-3)
    label(page, 'Astronomy Club', 340, 125, 85, 8, BLACK, weight=.13, rise=-3)


# Scene group shore
def beach_station(page, i):
    evening = 346 <= i <= 347 or 350 <= i <= 351 or i >= 355
    ink = (28, 24, 61) if evening else (41, 58, 89)
    wall = (195, 183, 216) if evening else (242, 242, 241)
    x, y = (129, 54) if evening else (130, 52)
    band(page, x, y, 53, 30, wall, rise=-7)
    label(page, 'Hikarigahama', x+1, y+3, 51, 9, ink, rise=-7, weight=.119)
    label(page, 'Station', x+4, y+18, 45, 8, ink, rise=-7, weight=.15)


def tickets(page, i):
    # Tight left crop in the passenger terminal. The times run off screen.
    bright = i in (288, 290)
    bg = (202, 211, 221) if bright else (173, 170, 168)
    ink = (50, 52, 69)
    red = (118, 44, 65)
    y = 36 if bright else 39
    band(page, 0, y-2, 38, 42, bg, rise=4)
    label(page, 'Tickets', 0, y+2, 37, 8, ink, rise=3, weight=.158)
    label(page, 'Bus', 1, y+15, 23, 7, red, align=0, rise=2)
    label(page, 'Shuttle', 1, y+27, 33, 7, red, align=0, rise=3)
    y = 179 if bright else 181
    band(page, 0, y, 21, 8, (227, 228, 233) if bright else (174, 172, 170))
    label(page, 'Times', 0, y+1, 21, 6, ink)


# Scene group fairlights
def night_market(page, i):
    # Keep the stone calligraphy, including portions behind the visitors.
    if i in (110, 111, 121):
        x = 90 if i == 110 else 48
        sideways(page, 'Moegino Shrine', x, 110, 8, 85, (84, 73, 95), down=True,
                 shadow=(WHITE, 1, 1))
        if i == 110:
            # The couple covers half the fleamarket sign.
            band(page, 144, 160, 11, 61, (219, 216, 217))
            band(page, 136, 162, 8, 17, (219, 216, 217))
            band(page, 137, 179, 8, 15, (219, 216, 217))
            band(page, 137, 194, 8, 25, (219, 216, 217))
            sideways(page, 'Flea Market', 146, 160, 8, 51, BLACK, down=True)
            sideways(page, 'Entry', 138, 183, 6, 26, BLACK, down=True)
            # Restore the blue arrow on the original board below the directions.
            for y in range(211, 219):
                for x in range(137, 146):
                    page.buf[640*y+x] = page.original[640*y+x]
        return
    sideways(page, 'Moegino Shrine', 48, 117, 8, 74, (113, 141, 163), down=True)
    red = (163, 40, 39)
    dark = (13, 8, 18)
    for x, y, w, h in ((129, 110, 14, 90), (143, 118, 10, 77),
                       (422, 137, 14, 70), (444, 122, 12, 78)):
        band(page, x, y, w, h, red)
        text = 'Moegino Shrine' if x in (129, 422) else 'Shrine Festival'
        sideways(page, text, x+(w-8)//2, y+1, 8, h-3, dark, down=True)
    # Keep the drawings of octopuses either side of the lettering.
    band(page, 479, 146, 60, 18, (74, 80, 132))
    label(page, 'Okonomiyaki', 479, 150, 60, 10, (224, 169, 119), shadow=(dark, 1, 1))
    band(page, 579, 146, 48, 16, (229, 192, 114))
    label(page, 'Takoyaki', 579, 148, 48, 9, dark, weight=.151)


def garden_arch(page, i):
    # Rebuild the horizontal beam from samples on each side of the iron letters.
    for x in range(384, 568):
        t = x-384
        y = 89+(t*11)//184
        for v in range(21):
            j = (y+v)*640+x
            if v < 15:
                page.buf[j] = page.original[j-(v+1+v%3)*640]
            else:
                a = page.original[(89+v)*640+380]
                b = page.original[(100+v)*640+569]
                page.buf[j] = page.mix(a, b, t*16//184)
    ink = (161, 57, 78) if i != 125 else (126, 66, 89)
    label(page, 'Nozomigahama Green Park', 385, 92, 181, 13, ink, weight=.145,
          rise=11, shadow=((25, 34, 49), -2, 1), contrast=.087)


# Scene group square
def department_store(page, i):
    if i != 205:
        orange, burgundy = (176, 84, 36), (51, 8, 24)
        band(page, 96, 0, 36, 120, orange)
        sideways(page, 'Special Exhibit', 113, 2, 16, 122, burgundy,
                 down=True, weight=.148)
        sideways(page, 'Collection', 97, 3, 8, 64, burgundy, down=True)
        band(page, 453, 0, 20, 124, (163, 187, 205))
        sideways(page, 'Welcome!', 455, 0, 16, 125, (62, 70, 98), down=True,
                 contrast=.14, stretch=1.33)
    # Keep the wood grain behind the raised gold letters.
    for y in range(117, 138):
        for x in range(153, 293):
            j = y*640+x
            page.buf[j] = page.original[y*640+295+x%12]
    label(page, 'Moegino Square', 157, 117, 134, 14, (222, 178, 58),
          shadow=((38, 28, 12), 2, 2), weight=.15, stretch=1.38, contrast=.175)


# Scene group fields
def baseball_nationals(page):
    # The top of the banner is outside the frame. Lower the title into view.
    for x in range(68, 357):
        k = (x-68)*16//289
        for y in range(19+(x-68)*15//289):
            offset = (x-68)*15//289
            a = page.original[640*max(0, y-offset)+63]
            b = page.original[640*(y-offset+15)+362]
            page.buf[y*640+x] = page.mix(a, b, k)
    label(page, 'High School Baseball Nationals', 71, 2, 280, 14,
          (30, 27, 33), rise=15, weight=.165, stretch=1.12)


def tennis(page):
    # Follow the tilt of the standing sign. A racquet bag overlaps one corner.
    band(page, 504, 101, 28, 149, (242, 232, 193), slant=-7)
    sideways(page, 'Inter-High Tennis', 509, 103, 16, 145, (54, 48, 55),
             down=True, weight=.138, lean=-7)
    protect(page, ((223, 496, 496), (230, 496, 500), (237, 496, 501),
                   (245, 496, 502), (250, 496, 502)))


# Scene group drama
def playbill(page, i):
    if i == 510:
        # A calligraphed motto over the magistrate, read right to left.
        page.paper((199, 0, 306, 17), (194, 0, 5, 17))
        label(page, 'BANISH EVIL', 202, 2, 99, 12, BLACK, weight=.188,
              tilt=.08, spacing=5.4)
    else:
        # Keep the original edge light, the folds in the curtain and
        # the little stand. Both plays use the same painted board.
        page.paper((468, 134, 482, 198), (465, 134, 3, 64))
        ink = (247, 221, 161)
        one, two = ('THE TALE', 'OF GENJI') if i == 509 else ('THE WIZARD', 'OF OZ')
        sideways(page, one, 466, 133, 7, 64, ink, weight=.152, spacing=4.8, stretch=1.1)
        sideways(page, two, 476, 139, 7, 53, ink, weight=.152, spacing=4.8, stretch=1.1)


def plan(page, i):
    if i in (436, 437):
        pets(page)
    elif 439 <= i <= 443:
        chicken(page, i in (440, 442))
    elif 629 <= i <= 632:
        love_stars(page, i == 629, i == 632)
    elif 633 <= i <= 636:
        planetarium(page, i == 633)
    elif i in (644, 645, 729, 828):
        aikido(page)
    elif 503 <= i <= 508:
        science_demo(page, i)
    elif i in (793, 799):
        exchange(page, 0 if i == 793 else -48)
    elif i in (879, 880):
        exam(page, i == 880)
    elif i == 887:
        hospital(page)
    elif i in (889, 890):
        outpatients(page)
    elif i == 888:
        hospital_night(page)
    elif 532 <= i <= 540 or i == 806:
        school_gate(page, i)
    elif i == 711:
        ranch(page)
    elif i == 721:
        track(page)
    elif i == 820:
        cheers(page)
    elif 196 <= i <= 202:
        dome(page, i)
    elif 240 <= i <= 244:
        bowl(page, i)
    elif i == 267:
        aqua(page)
    elif 378 <= i <= 381:
        station(page, i >= 380)
    elif i in (214, 215):
        sale(page)
    elif 407 <= i <= 412:
        bells(page)
    elif 881 <= i <= 883:
        candy(page, i == 881)
    elif i == 118:
        stalls(page)
    elif i == 119:
        shrine(page)
    elif i == 124:
        fortunes(page)
    elif i == 7:
        demo(page)
    elif i in (327, 328):
        fancy(page)
    elif 309 <= i <= 314:
        wheel(page)
    elif i in (325, 326):
        rangers(page)
    elif i in (45, 46):
        crepes(page)
    elif i == 123:
        offering(page)
    elif 245 <= i <= 247:
        rink(page, i)
    elif 338 <= i <= 340:
        fairground(page)
    elif 208 <= i <= 211:
        delicacies(page)
    elif i == 499:
        coffee(page)
    elif i == 707:
        harajuku(page)
    elif 216 <= i <= 227:
        electric_town(page, i)
    elif 525 <= i <= 529:
        hilltop_arrow(page, i)
    elif (448 <= i <= 450 or 453 <= i <= 455 or 466 <= i <= 468 or 473 <= i <= 476
          or 479 <= i <= 480 or 483 <= i <= 485 or 488 <= i <= 489
          or i in (741, 802, 843, 861)):
        home(page, i)
    elif 606 <= i <= 609:
        telescope(page)
    elif 344 <= i <= 357:
        beach_station(page, i)
    elif 287 <= i <= 291:
        tickets(page, i)
    elif i in (110, 111, 116, 117, 121):
        night_market(page, i)
    elif 125 <= i <= 128:
        garden_arch(page, i)
    elif 203 <= i <= 205:
        department_store(page, i)
    elif i == 719:
        baseball_nationals(page)
    elif i == 723:
        tennis(page)
    elif i in (509, 510, 511):
        playbill(page, i)
    else:
        raise ValueError(f'No art for {i}')
