"""English labels on the original 3D uniforms, signs and props in DATA1."""
from collections import Counter
import hashlib
import struct

import atp
import cardtype
import lettering
import newyear


# Disc sector, allocation, retail hash. Each selected texture gives the
# offsets of its pixels and palette in the unpacked model, its visible
# width and height, and its label. No geometry or palette is replaced.
SOURCES = {
    668: (46, 'a311de25a6fc52a9cdc77abbed2c912af70d126ae4dd9445aac43b4f4ff39947', (
        (0x21520, 0x26da0, 64, 64, 'tag Player'),
    )),
    1428: (46, '4f0fac721bd8a69267c1c33124f8c5a9f3a6507e2939f2e663a13ecc2b26ce01', (
        (0x1e700, 0x23b60, 64, 64, 'tag Aizawa'),
    )),
    1824: (33, '5791cb8eadaa040a1a8819f36e7bdf6e339983f8add85b5b00d96daa62196253', (
        (0x1d5a0, 0x23240, 64, 64, 'tag Tachibana'),
    )),
    1936: (31, 'cc4fd148851e9e940da681946c56c98c49bb0d007ffbba7ea06920bcbfe26475', (
        (0x1e150, 0x235b0, 64, 64, 'tag Tachibana'),
    )),
    2301: (51, '63f8c58c106623c3d317eec19f1cfaaee78dc86268565380362795d69601ec4e', (
        (0x227a0, 0x28020, 64, 64, 'tag Tachibana'),
    )),
    2366: (48, '3cfb34247cc4e15daedf260af223c387f9d57c0b773d4803b0e6fdaccf913b7f', (
        (0x23f20, 0x29fe0, 64, 64, 'tag Player'),
    )),
    2513: (48, '7d5750203f422650fdbcb4319065da122a352f83e0c131b01528f6a2c0ac07a7', (
        (0x23f90, 0x2a050, 64, 64, 'tag Player'),
    )),
    2726: (39, 'e6279484338c25c74c39861d20dccae79f3898cf5ad7ae4be53e1e723df46225', (
        (0x23cb0, 0x29d70, 64, 64, 'tag Izumi'),
    )),
    2884: (47, '22e9cf9660d344d3f3721eb45e5ccdef2484bc0b51adeac95cd89960a5b747a5', (
        (0x223a0, 0x27800, 64, 64, 'tag Watarai'),
    )),
    3052: (45, '795f54b90864f7af0d7c7db8b0e6ce4b199bc6484beb753441ae3557019e05e1', (
        (0x20010, 0x264f0, 64, 64, 'tag Oda'),
    )),
    3195: (38, '296f5a6e651d0cd26418277e488896b320c82e85f83ce57f9c4572ebce27cb6e', (
        (0x22db0, 0x28a50, 64, 64, 'tag Shiratori'),
    )),
    3418: (47, '2b30aae0e600771d3fd74b0fc98051d84e3cafca76f175ee10a723afb7438871', (
        (0x20160, 0x259e0, 64, 64, 'tag Kawai'),
    )),
    3715: (42, '99039a108d7c0946c1899d0ef6abe8c54c232ad2349d51dd801bbb276a8295b0', (
        (0x20fe0, 0x25c00, 64, 64, 'tag Shinjo'),
    )),
    3881: (42, '666cce1dd67d0b2d29a5e195140aa013b3cfb4f404b11f8f1da242fda3aba5c3', (
        (0x225f0, 0x28290, 64, 64, 'tag Yabe'),
    )),
    4025: (48, '608820fe3cddf025f288d61dd249379e847b373f84ee37326a8f64e1bd31881f', (
        (0x1fa20, 0x24e80, 64, 64, 'tag Makihara'),
    )),
    5466: (34, '4f567b8d4c8f3e5ff5d3f73a7707ff22eff1f0e465b96a729ed03d0913f1cb86', (
        (0x216b0, 0x27770, 64, 64, 'tag Tachibana'),
    )),
    5526: (42, 'c2e8cf80d307a84a7bfbf42cec2abc8f5004635637b1c01815795b0504ce5ae0', (
        (0x21520, 0x26da0, 64, 64, 'tag Player'),
    )),
    5875: (52, '710701ff62f0ecbfce347dc9dca638733bddcd95263a5c67bc0c6376f9a48209', (
        (0x2bb20, 0x313a0, 64, 64, 'tag Aizawa'),
    )),
    5927: (57, 'b44e8b6bce36baf711c9f70b9bff0127328902857d2fa6121d4df3cc79546413', (
        (0x2fb50, 0x357f0, 64, 64, 'tag Tachibana'),
    )),
    5984: (58, '474098640a2e2227f2da152d2e892e71bec5bb4537be26216cd356cd64370994', (
        (0x30f80, 0x36c20, 64, 64, 'tag Izumi'),
    )),
    6042: (56, '34998ffcc43d6608f7a81aa40744b24f1dd75dd1916d1590a7219713191febe5', (
        (0x2f720, 0x34fa0, 64, 64, 'tag Watarai'),
    )),
    6098: (55, 'b1c4b6704229ad65eb9a8d24f00ee056c30fb8ff27ca38d3b8ece968f0533a19', (
        (0x2d450, 0x33d50, 64, 64, 'tag Oda'),
    )),
    6153: (56, 'b95dcedf0895b1c298088800eaac2a616e7de1b2d9645bd6ba787ba7d7f1b988', (
        (0x301f0, 0x362b0, 64, 64, 'tag Shiratori'),
    )),
    6209: (53, 'caef418c29a2ba6b39acb306697d5234fefec59720a7a6f07f46c0e099dc3bee', (
        (0x2d810, 0x334b0, 64, 64, 'tag Kawai'),
    )),
    6262: (53, 'ff096f437ae7c2b6b450cb313cc4228223d1674f0b6c0c246f594b51fef728c6', (
        (0x2e420, 0x33460, 64, 64, 'tag Shinjo'),
    )),
    6315: (51, '87f48366b5e7ba65184cf3a9d9f0ee6a08d821c711f75e3a128319558210545c', (
        (0x2fa20, 0x35ae0, 64, 64, 'tag Yabe'),
    )),
    6366: (54, '04bf79214e42e9753647df3bf0ead1ba252bd24f8b217e75ecca8743d1d0e044', (
        (0x2cdb0, 0x32630, 64, 64, 'tag Makihara'),
    )),
    7682: (50, '2afba1fb3f73f66cd9eb5457e762e73fc77f51225397e0cbb01858f55f1cfa56', (
        (0x1fa10, 0x2f310, 256, 64, 'frog'),
    )),
    11302: (109, '23ae04ab2988f3af62c21a8be8d8c8ccf939be819fe7cadb36c9cdfea89975c6', (
        (0x2a560, 0x549e0, 512, 256, 'throw'),
    )),
    29030: (55, 'dc251776bf2276217620cffdf669f26c3eb7f65d486782ee219ea00ecb4094c4', (
        (0x1e740, 0x23ba0, 64, 64, 'tag Aizawa'),
    )),
    32716: (45, '78606e06a7933832afc475ba6bde4efe6a8f665f9a4dd06e1a5faade058580c6', (
        (0x1e740, 0x23ba0, 64, 64, 'tag Aizawa'),
    )),
    32768: (48, '343a630ee939c2a76dd7ed9a3539551b6a78122747517298d03615be7f976cdc', (
        (0x22030, 0x28690, 64, 64, 'tag Aizawa'),
    )),
    37355: (188, '8891e2c13b95a7e4a1e10c1e46d61f220fe431cc9a95e99076a820b1a61eaa99', (
        (0x69e50, 0x78550, 128, 128, 'left Aiz'),
        (0x6de70, 0x78970, 128, 128, 'right awa'),
    )),
    38118: (202, '3af6205a3793558c6f00a64566431fcb6a40d6412b7b1c7bbc757320c8bd7272', (
        (0x73780, 0x822a0, 128, 128, 'left Aiz'),
        (0x787c0, 0x82ae0, 128, 128, 'right awa'),
    )),
    57519: (57, '8d17683dec4eef31832302b552c47a331341699162fc8097dfbb57b467827794', (
        (0x22750, 0x27fd0, 64, 64, 'tag Tachibana'),
    )),
    62487: (209, '834d81294797a90a230ebba426bfc4f2c7562833c531ab349de792b43c0cf161', (
        (0x8d8f0, 0x93b30, 64, 64, 'tag Tachibana'),
    )),
    64603: (51, '7eca0c291a7f4d3f38871eb589939e9a90fc6896c07f8c055ff8c2d0e60debd8', (
        (0x22750, 0x27fd0, 64, 64, 'tag Tachibana'),
    )),
    64660: (53, '2a9e14e369d35c0eb7797ce05b96d61f58e7200d28d78640176bc2f572ff931b', (
        (0x260b0, 0x2cb30, 64, 64, 'tag Tachibana'),
    )),
    64719: (55, 'ab9a42413d47188b973beee81d1748939b7abf73adb6bcfb518fb7e89a747a90', (
        (0x26c00, 0x2bd60, 64, 64, 'tag Tachibana'),
    )),
    68928: (195, '61fe23e8478785b799d714f6b75cb01102706a8c8fde75454a14572e25defd1f', (
        (0x79a20, 0x834a0, 128, 128, 'chest Tachibana'),
    )),
    69723: (209, '2848c1b0370d37a1159add503cbe2348bf2a131e76f15b9bf05cbf2fac8926a2', (
        (0x837f0, 0x8ca90, 128, 128, 'chest Tachibana'),
    )),
    94396: (58, 'd0a31aed5bb5744331efdd1a8e134d757707ef9f1142b64784aa478c1b28159b', (
        (0x241c0, 0x29a40, 64, 64, 'tag Izumi'),
    )),
    99853: (52, '8c663c6e1dc6f7c8351e94c4e8a477cea554e31fe69986244bfcf7e63662d30b', (
        (0x241c0, 0x29a40, 64, 64, 'tag Izumi'),
    )),
    99914: (54, 'f9365ee35bcab823cf85a19fd464b0aca7240b9fc0dd2c01c31a9322e75984f1', (
        (0x27a10, 0x2e490, 64, 64, 'tag Izumi'),
    )),
    105575: (209, 'e37cbcd2ccf5e7480d71ef2df741272cd0e0f62500325a9553ea7134a75d69ae', (
        (0x7c6c0, 0x8b600, 128, 128, 'left Iz'),
        (0x806e0, 0x8ba20, 128, 128, 'right umi'),
    )),
    106509: (222, 'f6fa602f998484646d2666c60af8c29144b3feaff62e62d46fc3f8a7f0b5d2f6', (
        (0x85490, 0x947f0, 128, 128, 'left Iz'),
        (0x8a4d0, 0x95030, 128, 128, 'right umi'),
    )),
    125714: (57, 'd27b44fae6012895850634f2221aa84c4e903463c5e42d2996081a8d2a2c77d7', (
        (0x22350, 0x277b0, 64, 64, 'tag Watarai'),
    )),
    126426: (220, '413c10cdbe701ba141163bfbfdb18acc980b8d4a44a4d6ae723b1004fd5c7ccc', (
        (0x8d330, 0xa5df0, 224, 224, 'crest'),
        (0x997b0, 0xa6630, 128, 256, 'sash'),
    )),
    129338: (47, '5f5ea1b030e6ad213d1fbdc66dbff48a35f7beb55385bf73c7f2f22cea1c9e7f', (
        (0x22350, 0x277b0, 64, 64, 'tag Watarai'),
    )),
    129394: (49, '7a24b3df301b25351fce6ea63022865c531cc829a267a9981c50aecf5c69f6c0', (
        (0x25c30, 0x2c290, 64, 64, 'tag Watarai'),
    )),
    133844: (203, 'efa2189f77e717fbdfec10d685f9b4461ba858669a54a646d25106ff9a3799e6', (
        (0x7e9f0, 0x8d0f0, 128, 128, 'left Wat'),
        (0x82a10, 0x8d510, 128, 128, 'right arai'),
    )),
    134547: (217, 'b671d3e5bd12efc6b65230f4162f1d9ff8e3789c9e13d720a08d37c653807fe8', (
        (0x877b0, 0x962d0, 128, 128, 'left Wat'),
        (0x8c7f0, 0x96b10, 128, 128, 'right arai'),
    )),
    155036: (55, '71d370cc6f3b60807b2150feb09eb7986200546e8ae36b20d77680eb8a641602', (
        (0x20070, 0x26550, 64, 64, 'tag Oda'),
    )),
    161223: (46, 'f5360ef3d4ca6e6e73a9b8d17956f4ff8fdcf149e30350fe80f411cdee9d0762', (
        (0x20070, 0x26550, 64, 64, 'tag Oda'),
    )),
    161277: (49, '8f24c46e0b071acfe9175ab1a8e4ad4df738e122092354ac58eb2d18b72a8ac7', (
        (0x23a30, 0x2b110, 64, 64, 'tag Oda'),
    )),
    166027: (193, '50efee8710bc1a6bd6f8986e226d0efde23c3df7770934121dadbf62966282d7', (
        (0x6d5d0, 0x7c930, 128, 128, 'left O'),
        (0x715f0, 0x7cd50, 128, 128, 'right da'),
    )),
    166874: (206, '1b8cbfc9b6b3ab3239d7214ee6c1f4b2a7616c26052fc5710b02d1a94e92d338', (
        (0x76150, 0x858d0, 128, 128, 'left O'),
        (0x7b190, 0x86110, 128, 128, 'right da'),
    )),
    179551: (54, 'b4aba2faffe55b703632f168a377aa65a3d99ebbc67d98d372985da30e6e7676', (
        (0x22710, 0x287d0, 64, 64, 'tag Shiratori'),
    )),
    179605: (55, '2b45b139dc9fc5fdea782264ed3bf10d500514fe2e714f1771db571c3f9fa26d', (
        (0x23570, 0x29ff0, 64, 64, 'tag Shiratori'),
    )),
    182117: (165, '7eddf8b197bf8c00b18ec5ee9474ec05c82f02c5d3a9e01c41a4c6eaefa9a6f4', (
        (0x6e930, 0x7b330, 256, 128, 'chest Shiratori'),
    )),
    182716: (177, 'a3c8f227dd09b319886b0ea9742e74145a7289aca5bc0fa6f6a2cc552b06be2c', (
        (0x76fd0, 0x84e70, 256, 128, 'chest Shiratori'),
    )),
    197559: (57, '3752f1d9da7be75ae3a344a5e7b57114908abfa8691e6e968b73f6fe7283c396', (
        (0x20270, 0x25af0, 64, 64, 'tag Kawai'),
    )),
    201599: (47, 'e8593ae6e8d292b3e6f1e4970643f8f2060001597089a673a8b98bbeaa6657d2', (
        (0x20270, 0x25af0, 64, 64, 'tag Kawai'),
    )),
    201654: (50, 'd71854485fa42f20eced51d73b2c4be025adf22e49558c6b0759c3dd25b0554b', (
        (0x23d90, 0x2a810, 64, 64, 'tag Kawai'),
    )),
    205322: (199, 'fd3df8dce19d5331b7fd18353643533aca6891d9f5fdfb781c6f3036a83beec9', (
        (0x79c90, 0x88ff0, 128, 128, 'left Ka'),
        (0x7dcb0, 0x89410, 128, 128, 'right wai'),
    )),
    205930: (212, '75017ba5ec7f2425e3c490574965c3826f1b79adc1165cd6d8f9a825e79f6ceb', (
        (0x825e0, 0x91d60, 128, 128, 'left Ka'),
        (0x87620, 0x925a0, 128, 128, 'right wai'),
    )),
    230278: (53, '33728602137a55aaab8a1fcd30e134753b3805c6430ce2a9148b77815a40b621', (
        (0x21040, 0x25c60, 64, 64, 'tag Shinjo'),
    )),
    236248: (44, '31495dbf6b2ea02d9953ea1096c61bad49c360f19770d52bd1a66d7fb754b411', (
        (0x21040, 0x25c60, 64, 64, 'tag Shinjo'),
    )),
    236298: (46, 'ff1a0ab189645701f81450c85780ef927f73ba57ef101d6ab776cf3a5b7608b0', (
        (0x249f0, 0x2a810, 64, 64, 'tag Shinjo'),
    )),
    241981: (185, '972546b1ac79b3978759a1737a1cb06c33faca284466be8ce2a427f15583408f', (
        (0x74250, 0x818d0, 128, 128, 'left Shi'),
        (0x78270, 0x81cf0, 128, 128, 'right njo'),
    )),
    242166: (186, '237907e4a1f3e5da1abd2512e85f5c7b9a739290505de1c108860d9f42130982', (
        (0x74d70, 0x82810, 128, 128, 'left Shi'),
        (0x78d90, 0x82c30, 128, 128, 'right njo'),
    )),
    242352: (186, 'f7ec299019a0a812f21e4dfd7de68fcd66edb7889a8e85b3678824f31e5bb528', (
        (0x75d50, 0x83c10, 128, 128, 'left Shi'),
        (0x79d70, 0x84030, 128, 128, 'right njo'),
    )),
    242538: (189, '96f3ad87b05a848d7cee67889f2213f339d9a45eba3c51498bb76167e9d46400', (
        (0x75dc0, 0x87f00, 128, 128, 'left Shi'),
        (0x79de0, 0x88320, 128, 128, 'right njo'),
    )),
    243251: (199, '95ee8a3d9ea07c987b2c46f0796ab01663f1b17033c6da62e291217fcc5d2c7d', (
        (0x7d010, 0x8aab0, 128, 128, 'left Shi'),
        (0x82050, 0x8b2f0, 128, 128, 'right njo'),
    )),
    243450: (200, '9ec893a37e3d0a5cad5d243d2255bc7d4ae9403c098586f75b2a01f1cd2a1241', (
        (0x7db10, 0x8b9d0, 128, 128, 'left Shi'),
        (0x82b50, 0x8c210, 128, 128, 'right njo'),
    )),
    243650: (200, 'd616f8873c2a3bc1530b2e0932c6948b209e9d4acc564f092d4e42ed5387e78d', (
        (0x7eb20, 0x8ce00, 128, 128, 'left Shi'),
        (0x83b60, 0x8d640, 128, 128, 'right njo'),
    )),
    243850: (206, '0239b0f88b0b17f7a3aae8c8c306c885aa57307835678c9e4c384b9781dc072c', (
        (0x80f60, 0x934c0, 128, 128, 'left Shi'),
        (0x85fa0, 0x93d00, 128, 128, 'right njo'),
    )),
    254505: (47, 'c020f2fbdde640741035cd60645094069bbbde5c1be52549fa1e9c69ae7ceb36', (
        (0x22990, 0x28a50, 64, 64, 'tag Yabe'),
    )),
    254552: (48, 'f081dc7b9f5fc623e7d8d6dfb5511b08232215b03e39def22ca2788d55a4ef7d', (
        (0x23b40, 0x2a5c0, 64, 64, 'tag Yabe'),
    )),
    256338: (159, 'a466544d3545348abbb41c78e6afc84a138e23c9519429a776c2436a1715715b', (
        (0x7a1c0, 0x87820, 256, 128, 'chest Yabe'),
    )),
    256890: (169, 'a582049ac3a310bf410ae1d054c309c970e36d9f1321cab064f23682dcc0aba8', (
        (0x829f0, 0x914f0, 256, 128, 'chest Yabe'),
    )),
    276213: (55, '30cefefa6a6008fd04526ef7f01a15c6cc1c890a9d55b1497a1d11e100231e83', (
        (0x1f9d0, 0x24e30, 64, 64, 'tag Makihara'),
    )),
    280861: (48, 'ae8c8b30b6199c529f7ee4e9d15d2a004311677f1d0c450278b9aacea367ca05', (
        (0x1f9d0, 0x24e30, 64, 64, 'tag Makihara'),
    )),
    280915: (50, '02b6ce98b046e1d282b9edec083b7927297b1275e27d853e986616fff93904f5', (
        (0x23210, 0x29870, 64, 64, 'tag Makihara'),
    )),
    285173: (192, 'cb326b28da8f50f06144d39102df33b8300e071f5d0895c4e2192caef298fcef', (
        (0x6fb10, 0x7d5b0, 128, 128, 'left Maki'),
        (0x73b30, 0x7d9d0, 128, 128, 'right hara'),
    )),
    285949: (205, '4c15383cce572017847fc489e27ca1ac279e0b2dad4cf38f9175336b9a761b0d', (
        (0x789f0, 0x868b0, 128, 128, 'left Maki'),
        (0x7da30, 0x870f0, 128, 128, 'right hara'),
    )),
    291019: (45, 'c7958891af1671c374542538525a86828f56db9add7eaffb4c93282d49765fcd', (
        (0x20200, 0x25a80, 64, 64, 'tag Fake'),
    )),
    291064: (47, '0af0176158314ea8a14fc97abb88d9b5e76ccf47d2461ecb9b8a5d7eaced04cb', (
        (0x22350, 0x28590, 64, 64, 'tag Fake'),
    )),
    291333: (209, '9d63b5398d6f15ae0bc7c2312d3d26396b4cc3cb566607cfcaa61b1abc2c1ab8', (
        (0x85c10, 0x8c270, 64, 64, 'tag Mori'),
    )),
    292384: (63, '2ff11fd31a571b355665e2ebcade70b09ebab076da8997447440553099a5791e', (
        (0x217a0, 0x27440, 64, 64, 'tag Player'),
    )),
    292459: (64, '77af0d7f82f40433983d23bf7424968bc43d020e345c3093f34545ab23b75b03', (
        (0x22660, 0x28cc0, 64, 64, 'tag Player'),
    )),
    292608: (66, 'c863d63437217e0e669caff13a66e7f65a4db2fcf3d74a1112e04fb4ff715847', (
        (0x22f90, 0x287d0, 96, 64, 'tag Player'),
    )),
    293588: (50, 'b282c8c8540bda2a39e836a7e546dfbd6a3dd16f9656a622380f27e46f14e044', (
        (0x23360, 0x2a8e0, 96, 64, 'track Den'),
    )),
    293638: (51, '7d8fb10e9316096d3a80cc1740b3472653ffd9511cbdd3c137f573eb060c688c', (
        (0x23360, 0x2a8e0, 96, 64, 'track Raicho'),
    )),
    293689: (51, '67e08785d951c29c406fae014422e2b9a9d7f5e53f02020ccf41e3656acf7f66', (
        (0x23360, 0x2a8e0, 96, 64, 'track Sanryu'),
    )),
    293740: (51, 'c3f33e471d400fbb069c67961f6d458b702d24c9f6771e4a1314b80a1b1d7d52', (
        (0x23360, 0x2a8e0, 96, 64, 'track Fourth'),
    )),
    293791: (50, 'a3c0c38180f97d3c46549d6537b6beb9e053834162c1d2bd2dca0790390af7af', (
        (0x23360, 0x2a8e0, 96, 64, 'track Fate'),
    )),
    293841: (50, 'f743cba217c80a00bde268b800beeefbe7a0add9cdb90f2448700dcbf771747e', (
        (0x23360, 0x2a8e0, 96, 64, 'track Daydream'),
    )),
    293891: (51, 'e3af85b0aabeb91af3756f98d4a4dee98f9788fad859a875946772269cc4b9ff', (
        (0x23360, 0x2a8e0, 96, 64, 'track Seventh'),
    )),
    293942: (50, '0204daf0ef7cfc6b2ac511197ec459070bbdebfcecc2530563d34813b7771998', (
        (0x23360, 0x2a8e0, 96, 64, 'track Yamato'),
    )),
    293992: (51, '40673c3a5ad42fac1f991fafccc1f1d15da0ba9e5ab2ead8bd6dd8f288a67c94', (
        (0x23360, 0x2a8e0, 96, 64, 'track Ninth'),
    )),
    294043: (51, '1b350cb7991414c22c3107bcd3e4cc8bb70da176302613cfd8c56d2d37c32912', (
        (0x23360, 0x2a8e0, 96, 64, 'track Saitama'),
    )),
    294094: (51, '77482ee308fdcd996b337afc76127eac9b0c3713407d3abd69341654653ff2d7', (
        (0x23360, 0x2a8e0, 96, 64, 'track Haniwa'),
    )),
    294145: (50, '0ebac0e7d68d9207a35a70db30890cdd4d032214741b79456d33f02ec1bc51b1', (
        (0x23360, 0x2a8e0, 96, 64, 'track Tanbi'),
    )),
    294246: (51, 'd9e44e52a2906090d49a12358ad81fde8c0aeb734fb0ea95e34923e9555de45b', (
        (0x23360, 0x2a8e0, 96, 64, 'track Daimon'),
    )),
    294431: (49, '36ae839b441638c34e631377e543683219df69d61d6437244ec15accdc478257', (
        (0x23ae0, 0x2bae0, 64, 48, 'patch Sanryu'),
    )),
    294480: (49, '0b827debcd5c731770d336d69f1f6087bff70c2172a56a7ac922e78ff1913a7f', (
        (0x23b00, 0x2bb00, 64, 48, 'patch Fourth'),
    )),
    294529: (49, 'aba7a1016c8f9e7f3ef62ed0bd41bb9e7aef82202eaed94b63de590154727ac6', (
        (0x23ae0, 0x2bae0, 64, 48, 'patch Fate'),
    )),
    294578: (49, 'ca3bd971d6d684769d2675f1a676edcef1cfa7ccb4368e740e9a53326c958a71', (
        (0x23c80, 0x2c0a0, 64, 48, 'patch Daydream'),
    )),
    294627: (49, 'f0288d8186ab57933191d9889066779a87657860c3f2c2aa536c3212424d9a80', (
        (0x23b00, 0x2bb00, 64, 48, 'patch Seventh'),
    )),
    294676: (49, '95ba2a44e66a434133b0282e0c603540f7cc176bfbae0d0e0954ea9e4b5db64e', (
        (0x23ae0, 0x2bae0, 64, 48, 'patch Yamato'),
    )),
    294725: (49, 'ac75922db44a056a9d702b07990ba4ac88130e1e6cb8ef55a63b0a24138c0608', (
        (0x23ae0, 0x2bae0, 64, 48, 'patch Ninth'),
    )),
    294774: (49, 'e773a7adab9e8fe9990567130e5e40166bb868ee5b2af92e8436cb1f325201fe', (
        (0x23ae0, 0x2bae0, 64, 48, 'patch Saitama'),
    )),
    294823: (49, '872565d382c226921797f44f50b71fc464e57c233fd039a9ca79aadb7f5b1119', (
        (0x23ae0, 0x2bae0, 64, 48, 'patch Tanbi'),
    )),
    294872: (49, '9aca8d7a90e78afccd306637b7e4f9bdf517ddfccd5d5d08b72a157494ab6183', (
        (0x23ae0, 0x2bae0, 64, 48, 'patch Haniwa'),
    )),
    294970: (49, '7e1a9b7a5c4587df7a5ab39d7049d0e2757f83b581f7d628624cfc0f9b0bed23', (
        (0x23ae0, 0x2bae0, 64, 48, 'patch Daimon'),
    )),
    295254: (48, '0a046525751022bb22643c64f95ea3586b462089e7dd74a894108917167e7cb3', (
        (0x22160, 0x2a5a0, 56, 56, 'back Sanryu'),
        (0x232c0, 0x2ba40, 44, 36, 'short Sanryu'),
    )),
    295302: (48, '5bad5b9072bd371fd2c885f66132a018569d7a1e7a678a4dbb75e0bfab79b940', (
        (0x22160, 0x2a5a0, 56, 56, 'back Fourth'),
        (0x232c0, 0x2ba40, 44, 36, 'short Fourth'),
    )),
    295398: (48, 'edeb638a2005e588fd2fb80d9cc975ba6b09bb3a7ca43a5e95613aaee9f2e1b6', (
        (0x22170, 0x2a5b0, 56, 56, 'back Daydream'),
        (0x232d0, 0x2ba50, 44, 36, 'short Daydream'),
    )),
    295446: (48, '08888cdf066e5dc3c686c99f4e6b5e61a035219989b387d476b3647b5f6e0d0a', (
        (0x22170, 0x2a230, 56, 56, 'back Seventh'),
        (0x23370, 0x2baf0, 44, 36, 'short Seventh'),
    )),
    295494: (48, '3958f1b36023fad14808f0c4b1d437a0b0b58688083a572128ee7ecf00423260', (
        (0x22160, 0x2a5a0, 56, 56, 'back Yamato'),
        (0x232c0, 0x2ba40, 44, 36, 'short Yamato'),
    )),
    295542: (48, '3ce47edd4ee816e9793c8a43cbb502dc993849b4a64465c1c558eecbfcc21dd5', (
        (0x22160, 0x2a5a0, 56, 56, 'back Ninth'),
        (0x232c0, 0x2ba40, 44, 36, 'short Ninth'),
    )),
    295590: (49, 'f00807d1e085f6c2ee03d51e18956c023285fa511cccbf97bbd3bc9bb9bda32e', (
        (0x22160, 0x2a5a0, 56, 56, 'back Kokuryu'),
        (0x232c0, 0x2ba40, 44, 36, 'short Kokuryu'),
    )),
    295639: (48, '4101d867693c2b97b66bc1e054d5ecaeeffab7c2a0b398fa374660cf169a529a', (
        (0x21dd0, 0x2a210, 56, 56, 'back Nippon'),
        (0x22f30, 0x2b6b0, 44, 36, 'short Nippon'),
    )),
    295687: (48, 'b9963bad20187c223b62ff38e54c7882e997ea053d030d994cf69e0ab9ce8d38', (
        (0x21b90, 0x29fd0, 56, 56, 'back Saitama'),
        (0x22cf0, 0x2b470, 44, 36, 'short Saitama'),
    )),
    295735: (48, '7d292f85e3f084f633fb1e4f6c6d9a6b3b43f7c591f3f25b3daa7ff3949eabd7', (
        (0x22020, 0x2a040, 56, 56, 'back Tanbi'),
        (0x23180, 0x2b4e0, 44, 36, 'short Tanbi'),
    )),
    295783: (48, '852140571ad6aa9bb0a8ccce6195593db1ba3510ebd5b92352c2f6849f42edb2', (
        (0x21dd0, 0x2a210, 56, 56, 'back Haniwa'),
        (0x22f30, 0x2b6b0, 44, 36, 'short Haniwa'),
    )),
    295831: (49, '56136c48b9adae10bd6dcdd25d49e3f2b134556a510be3b591f7ec35555dba7b', (
        (0x22160, 0x2a5a0, 56, 56, 'back Miyagi'),
        (0x232c0, 0x2ba40, 44, 36, 'short Miyagi'),
    )),
    295880: (49, 'ee9e84a537f1406b4311374a5a089cd310de252c1b8a4db32ff00171453f0d95', (
        (0x22160, 0x2a5a0, 56, 56, 'back Daimon'),
        (0x232c0, 0x2ba40, 44, 36, 'short Daimon'),
    )),
    295952: (47, '81be9a76d802f3e1a0ddf56c83d2521b64bd383f1bca04f827abb1ffb82db033', (
        (0x22b30, 0x2a170, 48, 48, 'cap Den'),
    )),
    295999: (48, '26584f6ea929a47deb0487ebf46c93d0c7ee9f2f3be6be56b27358668d12b940', (
        (0x23050, 0x2a7b0, 48, 48, 'cap Raicho'),
    )),
    296047: (48, '7984767bd15011924d9e5c2ff66524cd219fff638ca6c0ad3b87cd240c129b7c', (
        (0x22b30, 0x2a170, 48, 48, 'cap Sanryu'),
    )),
    296095: (48, '3da7024a5bd2002b9dac06084cd56ddcfcf0ada77e8c829d51b3e9a1e754919c', (
        (0x22b30, 0x2a170, 48, 48, 'cap Fourth'),
    )),
    296143: (48, '205acbf323c0aa9f5d5616363d2ff288ec7c79143a86a79b3aa10f40b83818d4', (
        (0x235c0, 0x2b0e0, 48, 48, 'cap Fate'),
    )),
    296191: (48, 'f0f6014ddc8a5d6830bf3e653bd7954e77ea4bf31067cfab7cc702eb19d9ab6e', (
        (0x23050, 0x2a7b0, 48, 48, 'cap Daydream'),
    )),
    296239: (48, 'e1bcf17e999dadf27b155d80240abe73b5760a9797c091b7c0b37d8d51aeafd3', (
        (0x23050, 0x2a7b0, 48, 48, 'cap Seventh'),
    )),
    296287: (48, 'a54b5c44f5079c6adbb9a4b33d7548d150594c15a07e8ff53372e5fb6001b8ac', (
        (0x23050, 0x2a7b0, 48, 48, 'cap Yamato'),
    )),
    296335: (48, 'c9dae128adde795d1cb710619e7b42e20774f0c89af2cb60f165aca403c1723a', (
        (0x235c0, 0x2b0e0, 48, 48, 'cap Ninth'),
    )),
    296383: (48, '9788341a6bfae40666403b6b1928cda5c4ee4b83edf1bc135964e557d8c08e21', (
        (0x22b30, 0x2a170, 48, 48, 'cap Saitama'),
    )),
    296431: (48, 'c576c8498d764d7a27b91507272737c43d37e11430e2ff049a19c9aefd3da1c6', (
        (0x23050, 0x2a7b0, 48, 48, 'cap Haniwa'),
    )),
    296479: (48, '7ebf268f14888aa21f91202235c7af498d4b230a41c8d375959285baca2e0f7a', (
        (0x23050, 0x2a7b0, 48, 48, 'cap Tanbi'),
    )),
    296575: (49, 'f7fae5f88bfb05937775ec0aadf00418af52b466f982b9e8c6281fa9471d0f98', (
        (0x235c0, 0x2b0e0, 48, 48, 'cap Daimon'),
    )),
    296643: (47, 'bdd406b56a4d9193097781d52e57562ebb1ea1a962ea0466f4a0355c6fe005bd', (
        (0x241f0, 0x2d980, 128, 43, 'stripe Den'),
    )),
    296690: (47, '39a462b9c986865a36fc93889c73abf9190a0b1f5a7785ba5abf82e0cbe41436', (
        (0x24240, 0x2daf0, 128, 43, 'stripe Raicho'),
    )),
    296737: (47, 'cf60b1cc946b418cc77ee9f0f88302f432e195091623b553a8577b220cd00c8d', (
        (0x24080, 0x2d810, 128, 43, 'stripe Sanryu'),
    )),
    296784: (47, '90695a08c4011fdc898751add4d9ef4cd1509f256107417a39c079b0924e93a2', (
        (0x24240, 0x2daf0, 128, 43, 'stripe Fourth'),
    )),
    296831: (47, '89c63d183ce94e94767fea8a8aab34ce0c349f601b1e143c286209dec8d2c020', (
        (0x241f0, 0x2d980, 128, 43, 'stripe Fate'),
    )),
    296878: (48, '613d78927b814c3d94affbd8c677db446179c9608ef28dd787b91c49a29154df', (
        (0x24240, 0x2daf0, 128, 43, 'stripe Daydream'),
    )),
    296926: (48, '7795574a0be4081ca04f949b7a7af8c20d3df365cb7ab9aefbfa465002ce1b59', (
        (0x18db0, 0x26770, 32, 32, 'cap Seventh'),
        (0x24240, 0x2daf0, 128, 43, 'stripe Seventh'),
    )),
    296974: (46, '603c215ba185feb6b59f4aee525560c0e09804cfc67b8e8ac815aa26a692eac6', (
        (0x23850, 0x2d520, 128, 43, 'stripe Yamato'),
    )),
    297020: (47, '08932f7ea3d8a75d78869a641b5080dabe56fb292f173ff364bb523921883812', (
        (0x241f0, 0x2d980, 128, 43, 'stripe Ninth'),
    )),
    297067: (48, 'd115f2743220ea82ead3712b28da597ee77b3f16e6d4f4699c87d72b559c7683', (
        (0x24240, 0x2daf0, 128, 43, 'stripe Saitama'),
    )),
    297115: (47, 'b8446f1240d8b85ffb3c3d961c484dc21cd779444d5b144cbce736b3a0a4efa8', (
        (0x24240, 0x2daf0, 128, 43, 'stripe Tanbi'),
    )),
    297162: (48, 'abb646223818ccdbdca4cb3a5f6246c6e013fc139d79868443ce8baadd95857b', (
        (0x24240, 0x2daf0, 128, 43, 'stripe Haniwa'),
    )),
    297257: (48, '371c750e829757931fd0f4aed273c4a032265d33092ac91ca5840d50e3c8b6a8', (
        (0x24240, 0x2daf0, 128, 43, 'stripe Daimon'),
    )),
    298862: (100, '63bdad9e0bc455afc009dd2f3030bd9eb207ba676bad49e0fc70bfaf41569089', (
        (0x134b0, 0x18db0, 85, 128, 'aikido'),
    )),
    298962: (99, '5756e36c35b7eadad9c64ac55a2dc4904e21b5d89e100eff324fff54c676e7c7', (
        (0x134b0, 0x18db0, 85, 128, 'aikido'),
    )),
    299428: (14, 'd122f1116dfd3d09a6f888a3d9426f612e63c7700e70de7b0b4eff7de522d5ca', (
        (0x57e0, 0x7b20, 53, 77, 'agenda'),
        (0x6ee0, 0x8fc0, 64, 32, 'council'),
        (0xb090, 0xc8c0, 76, 77, 'vote Approved'),
        (0xcd00, 0xe530, 76, 77, 'vote Approved'),
        (0xe970, 0x101a0, 76, 77, 'vote Approved'),
        (0x105e0, 0x11e10, 76, 77, 'vote Approved'),
        (0x12250, 0x13a80, 76, 77, 'vote Approved'),
        (0x13ec0, 0x156f0, 76, 77, 'vote Rejected'),
        (0x15b30, 0x17360, 76, 77, 'vote Rejected'),
        (0x177a0, 0x18fd0, 76, 77, 'vote Rejected'),
        (0x19410, 0x1ac40, 76, 77, 'vote Rejected'),
        (0x1b080, 0x1c8b0, 76, 77, 'vote Rejected'),
    )),
    299488: (3, '38a63edf27b76588efda77a2b15b40c614b2b2905e02ed7d13e4b4702b9f6348', (
        (0x2ad0, 0x3890, 64, 32, 'council'),
    )),
    299495: (3, 'a359538d4ca46bdc5a29c17a91676de297cf6c000b0a484e2acc897370e3f4cd', (
        (0x2270, 0x3490, 48, 64, 'exam'),
    )),
    299640: (14, '545c8d2cfaf96706f487e0d03e33415b19846424829e9cbe2161aaaa11486ac1', (
        (0x9020, 0x10960, 128, 40, 'start'),
    )),
    299919: (14, '993aa9370a2bbf8b9b48d40d17cfc66c12d33953bf40bbe11931173fbe11eb1d', (
        (0x10980, 0x141a0, 128, 112, 'servo'),
        (0x145e0, 0x17e00, 128, 112, 'sensors'),
        (0x18240, 0x1ba60, 128, 112, 'pulse'),
    )),
}


def paint(data, spec):
    """Only edit visible pixels. Rows are stored in multiples of eight."""
    pos, palette, w, h, label = spec
    stride = (w+7) & ~7
    ident, = struct.unpack_from('<I', data, pos-32)
    if (struct.unpack_from('<3H', data, pos-24) != (w, h, 8)
            or struct.unpack_from('<4I', data, pos-16) != (stride*h, stride*h+16, 0, 0x99000000)
            or struct.unpack_from('<I', data, palette-32)[0] != ident
            or struct.unpack_from('<6I', data, palette-24) != (0, 0, 1024, 1040, 0, 0x99000000)
            or not pos+stride*h <= palette-32 <= len(data)-1056):
        raise ValueError(f"Unexpected model texture at {pos:x}: {label}")
    raw = b''.join(data[k:k+w] for k in range(pos, pos+stride*h, stride))
    colors = []
    for i in range(256):
        p = palette+4*(i ^ 24 if i & 24 in (8, 16) else i)
        colors.append(tuple(data[p:p+3]))
        if i in raw and data[p+3] != 128:
            raise ValueError(f"Unexpected transparent ink on {label}")
    page = newyear.Card(raw, w, h, colors)
    kind, _, name = label.partition(' ')
    if kind in ('track', 'patch', 'back', 'short', 'cap', 'stripe'):
        uniform(page, kind, name)
    elif kind in ('tag', 'left', 'right', 'chest'):
        badge(page, kind, name)
    else:
        prop(page, kind, name, data)
    if len(page.buf) != w*h or page.buf == raw or not set(page.buf) <= set(raw):
        raise ValueError(f"Invalid lettering on {label}")
    for j in range(h):
        k = pos+stride*j
        data[k:k+w] = page.buf[j*w:(j+1)*w]


def rebuild(block, specs, checksum):
    raw = bytearray(atp.decode(block[:-4], 2**21))
    for spec in specs:
        paint(raw, spec)
    packed = atp.encode(raw, quick=True)
    if len(packed)+4 > len(block):
        packed = atp.encode(raw)
    if len(packed)+4 > len(block) or atp.decode(packed, len(raw)) != raw:
        raise ValueError(f"Model needs {len(packed)+4} of {len(block)} bytes")
    payload = packed.ljust(len(block)-4, b'\0')
    return payload+checksum(payload)


def replacements(iso, base, checksum):
    patches = {}
    for sector, (count, digest, specs) in SOURCES.items():
        address = base + 2048*sector
        iso.seek(address)
        block = iso.read(2048*count)
        if hashlib.sha256(block).hexdigest() != digest or checksum(block[:-4]) != block[-4:]:
            raise ValueError(f"Unexpected 3D model at {sector}")
        patches[address] = rebuild(block, specs, checksum)
    return patches


def bitmap(p, x, y, width, text, ink, sy=1):
    lettering.draw(p.buf, p.width, x, y, width, text, ink, None, 1, sy, stroke=0)


def initial(p, text, x, y, w, h, ink, **style):
    for i, ch in enumerate(text):
        p.pen(ch, x, y+h*i, w, h-7, ink, **style)


def prop(p, kind, name, data):
    if kind == 'frog':
        # Repeat the machine's speckled orange plastic under the name.
        p.paper((50, 22, 205, 47), (2, 22, 45, 25))
        p.pen('FROG TOSS', 46, 25, 164, 18, 173, weight=.21,
              tilt=.06, spacing=5.7, stretch=1.27, shadow=(101, 1, 2))
    elif kind == 'throw':
        # The framed calligraphy hanging in the Pillow Fight room.
        p.paper((261, 131, 282, 164), (261, 119, 21, 10))
        p.pen('Toss', 261, 142, 20, 8, 0, weight=.18, tilt=.07)
    elif kind == 'crest':
        # Keep the circular rim and the small corner swatch.
        for y in range(50, 180):
            for x in range(46, 176):
                if (x-111)**2+(y-114)**2 <= 61**2:
                    p.buf[224*y+x] = 1
        p.pen('M', 65, 81, 92, 67, 34, weight=.2, tilt=.1, contrast=.24, stretch=1.5)
    elif kind == 'sash':
        p.fill((2, 16, 57, 226), 1)
        initial(p, "MOEGINO", 5, 22, 46, 29, 40, weight=.185, tilt=.06, stretch=1.5)
    elif kind == 'aikido':
        # Preserve the wooden frame and the inner gold edge.
        p.paper((14, 6, 72, 121), (14, 6, 58, 1))
        initial(p, "AIKIDO", 20, 12, 44, 19, 0, weight=.18, tilt=.08,
                stretch=2.15, contrast=.19)
    elif kind == 'agenda':
        p.fill((3, 4, 52, 73), 1)
        p.pen("Today's", 3, 21, 47, 11, 0, tilt=.08, weight=.132)
        p.pen("Agenda", 3, 44, 47, 12, 0, tilt=.06, weight=.132)
    elif kind == 'council':
        p.fill((2, 5, 61, 27), 2)
        p.pen('STUDENT', 3, 7, 58, 7, 0, weight=.177, spacing=6.1, stretch=1.27)
        p.pen('COUNCIL', 3, 18, 58, 7, 0, weight=.177, spacing=6.1, stretch=1.27)
    elif kind == 'exam':
        # Sample answer sheet, not a menu. Keep the circled third answer,
        # question numbers, ruling, and upper/lower case distinction.
        p.fill((2, 2, 46, 12), 1)
        bitmap(p, 2, 3, 44, 'PLAYER', 0)
        for row, letter in ((0, 'A'), (1, 'a'), (3, 'c')):
            top = 14+12*row
            p.fill((20, top, 33, top+7+(row == 3)), 1)
            bitmap(p, 20, top-1+(row == 3), 13, letter, 0)
    elif kind == 'start':
        # Twenty pixels of space on the small pink key.
        for j in range(28, 33):
            p.fill((92, j, 112, j+1), (137, 119, 169, 136, 149)[j-28])
        for i, glyph in enumerate(('74717', '72222', '25755', '65655', '72222')):
            for y, row in enumerate(glyph, 28):
                for x in range(3):
                    if (int(row) << x) & 4:
                        p.buf[y*128+93+4*i+x] = 2
    elif kind == 'vote':
        # Five successive palettes fade in each verdict. Use the darkest
        # ink on this frame, preserving the original steps of the fade.
        ink = min(set(p.original), key=lambda i: sum(p.palette[i]))
        p.fill((0, 0, 76, 77), 0)
        p.pen(name, 3, 28, 70, 15, ink, weight=.13, tilt=.09, bounce=.7)
    elif kind in ('servo', 'sensors', 'pulse'):
        diagram(p, kind, data)
    else:
        raise ValueError(f"Unknown sign {kind}")


def diagram(p, kind, data):
    """Rika's slides. Retain the arrows, chip pictures and timing plots."""
    def clear(x1, y1, x2, y2):
        # Match the falloff of the projector light behind the Japanese.
        for y in range(y1, y2):
            for x in range(x1, x2):
                # Take the light from the blank frame of this slide.
                i = data[52512+y*128+x]
                q = 66880 + 4*(i ^ 24 if i & 24 in (8, 16) else i)
                p.buf[y*128+x] = p.shade(tuple(data[q:q+3]))

    pen = p.shade((0, 0, 0))
    if kind == 'servo':
        clear(1, 59, 43, 76)
        clear(57, 61, 124, 97)
        bitmap(p, 2, 64, 40, 'Servo', pen)
        for n, text in enumerate(('Each joint', 'speeds up', 'or slows', 'on its own')):
            bitmap(p, 57, 62+n*9, 67, text, pen)
    elif kind == 'sensors':
        clear(38, 25, 85, 33)
        clear(73, 94, 116, 106)
        bitmap(p, 34, 25, 55, '6 sensors', pen)
        bitmap(p, 73, 96, 48, 'Feedback', pen)
    elif kind == 'pulse':
        for x in (40, 67, 96):
            # Keep the lightning symbol to the left of each signal.
            clear(x-1, 7, x+6, 22)
            bitmap(p, x-1, 12, 21, 'Sig.', pen)
        clear(18, 79, 115, 89)
        bitmap(p, 15, 81, 108, 'Control interrupt', pen)


def contrasting(p, paper):
    def distance(i):
        return sum((a-b)**2 for a, b in zip(p.palette[i], p.palette[paper]))

    return max(sorted(set(p.original)), key=distance)


def badge(p, kind, name):
    # The small race uniforms have only two inks. The large gym shirts
    # have a separate patch for each kanji on most of the girls' shirts.
    w, h = p.width, p.height
    paper = Counter(p.original).most_common(1)[0][0]
    ink = contrasting(p, paper)
    p.fill((0, 0, w, h), paper)
    if kind == 'tag':
        if len(set(p.original)) == 2:
            bitmap(p, 1, 26, 62, name.upper(), ink, 2)
        else:
            p.pen(name, 3, 25, 58, 13, ink, weight=.14, tilt=.06, spacing=5.4)
    elif kind == 'chest':
        size = 22 if w == 128 else 39
        p.pen(name, 7, 64-size//2, w-14, size, ink, tilt=.07,
              contrast=.15, weight=.14, spacing=4.6)
    else:
        # Leave half a character space at the seam, not two centred words.
        size = 34 if name in ('Maki', 'hara', 'Wat', 'arai') else 43
        p.pen(name, 5, 64-size//2, w-10, size, ink, tilt=.055,
              weight=.14, contrast=.14, spacing=4.8,
              align=1 if kind == 'left' else 0)


# Printed team names use the short form of the tournament table. The
# track, cap, tennis, soccer and baseball uniforms have different cuts.
TEAMS = {
    'Den': "Den'en", 'Fourth': '4th', 'Seventh': '7th', 'Ninth': '9th',
    'Daimon': 'S. Daimon', 'Yamato': 'S. Yamato', 'Miyagi': 'Neo Miyagi',
}
TRIM = {
    # Left and right sides of each baseball shirt. The gap between them is the placket.
    'Den': ("Den'en", "Acad."), 'Raicho': ('', 'Raicho'),
    'Sanryu': ('', 'Sanryu'), 'Fourth': ('4th', 'High'), 'Fate': ('Fate', 'Acad.'),
    'Daydream': ('Daydream', ''), 'Seventh': ('7th', 'High'),
    'Yamato': ('Super', 'Yamato'), 'Ninth': ('9th', 'High'),
    'Saitama': ('Dai', 'Saitama'), 'Tanbi': ('Hyogo', 'Tanbi'),
    'Haniwa': ('Hyuga', 'Haniwa'), 'Daimon': ('Super', 'Daimon'),
}


def uniform(p, kind, name):
    w, h = p.width, p.height
    short = TEAMS.get(name, name)
    paper = Counter(p.original).most_common(1)[0][0]
    ink = contrasting(p, paper)
    if kind == 'back':
        # These panels face backwards on the mesh. Mirror only the new
        # school name. The jersey number immediately below it is original.
        stop = 20 if name == 'Saitama' else 19 if name in (
            'Sanryu', 'Daydream', 'Ninth', 'Kokuryu', 'Nippon', 'Tanbi') else 18
        ink = Counter(p.original[:w*16]).most_common(2)[1][0]
        if name in ('Haniwa', 'Tanbi'):
            ink = contrasting(p, paper)
        p.fill((0, 0, w, stop), paper)
        size = 10 if len(short) >= 7 or 'y' in short else 12
        dots = cardtype.write(short, 2, 0, w-4, size, weight=.14, spacing=5, stretch=1.12)
        top = min(y for x, y in dots)
        shift = (stop-1-top-max(y for x, y in dots))//2
        if not all(0 <= y+shift < stop for x, y in dots):
            raise ValueError(f'Number overlaps the name on {name} uniform')
        p.stamp(dots, ink, dy=shift)
        for y in range(stop):
            p.buf[y*w:(y+1)*w] = p.buf[y*w:(y+1)*w][::-1]
    elif kind == 'stripe':
        p.paper((0, 1, w, h), (0, 0, w, 1))
        if name == 'Daydream':
            dots = cardtype.write(name, 5, 11, 118, 18, weight=.18, tilt=.045)
            for dx in (-2, 0, 2):
                for dy in (-2, 0, 2):
                    p.stamp(dots, paper, dx, dy)
            p.stamp(dots, 160)
        else:
            ink = {'Tanbi': 2, 'Haniwa': 15}.get(name, ink)
            for x, text in zip((3, 79), TRIM[name]):
                if text:
                    size = 12 if len(text) > 4 else 16
                    p.pen(text, x, 20-size//2, 46, size, ink, weight=.14, spacing=5.4)
    elif kind == 'patch':
        patch(p, name, short, paper, ink)
    else:
        p.fill((0, 0, w, h), paper)
        if kind == 'cap':
            letter = {'Fourth': '4', 'Seventh': '7', 'Ninth': '9'}.get(name, name[0])
            size = 15 if w == 32 else 20
            p.pen(letter, 3, h//2-size//2, w-6, size, ink, weight=.22, stretch=1.15)
        elif kind == 'short':
            text = {'Daydream': 'DD', 'Daimon': 'SD', 'Yamato': 'SY', 'Miyagi': 'Neo', 'Nippon': 'DN',
                    'Saitama': 'DS', 'Tanbi': 'HT', 'Haniwa': 'HH'}.get(name, short)
            size = 10 if len(text) > 4 else 15
            p.pen(text, 2, 18-size//2, w-4, size, ink, weight=.16, spacing=4.9, stretch=1.2)
        else:
            size = 16 if len(short) > 6 else 20
            p.pen(short, 5, 32-size//2, w-10, size, ink, weight=.15, contrast=.1, tilt=.04)


def patch(p, name, text, paper, ink):
    p.fill((0, 0, 64, 48), paper)
    if name in ('Sanryu', 'Fourth', 'Fate'):
        field = 2
        ink = {'Sanryu': 73, 'Fourth': 168, 'Fate': 21}[name]
        p.fill((4, 10, 60, 38), field)
        p.fill((4, 13, 60, 15), paper)
        p.fill((4, 33, 60, 35), paper)
    size = 10 if len(text) >= 7 or name == 'Sanryu' else 12
    y = 24-size//2-(2 if 'y' in text else 0)
    dots = cardtype.write(text, 5, y, 54, size, weight=.15, spacing=5.3, stretch=1.25)
    if name not in ('Sanryu', 'Fourth', 'Fate'):
        edge = {'Seventh': 28, 'Tanbi': 8, 'Haniwa': 198, 'Daimon': 53}.get(name)
        if edge is not None:
            for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                p.stamp(dots, edge, dx, dy)
    p.stamp(dots, ink)
