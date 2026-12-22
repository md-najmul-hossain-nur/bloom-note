from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np
import pygame


WIDTH, HEIGHT = 1080, 1920
BACKGROUND = (0, 0, 0)
SEED = 31
VIEW_WIDTH = 1.0

FRAME_WIDTH = 584.0
CAMERA_CENTER = (287.0, 492.0)
SPRITE_DETAIL = 1.25
SUPERSAMPLE = 2

CHAR_SIZE = 6.75
LINE_HEIGHT = 0.90
BOLD = True
CELL_SAMPLES = (3, 5)
CELL_FILL = 0.62
BRIGHTNESS = 1.22
SHARPNESS = 0.85
GLOW_TINT = 0.25
EDGE_CONTRAST, EDGE_SHARE = 0.06, 0.21
EDGE_FILL = 0.35
EDGE_LIGHT = 1.12
DARKEST_LETTER = 0.035
FONT_NAMES = "consolas,jetbrainsmono,couriernew,dejavusansmono,menlo,monospace"
HUD_SIZE, HUD_MARGIN = 26, 56
USERNAME = "diamondart.dev"
HUD_COLOR = (225, 225, 230)
HUD_DIM = (118, 116, 130)

GROUND = 960.0
LEAN, LEAN_HEIGHT = -10.24, 900.0  # sapların rüzgârla sola eğilmesi
TILTS = (-3.69, -2.07, -0.85, -1.82)  # çiçek başlarının eğimi (derece)
PETAL_TILT, PETAL_SIZE, PETAL_TWIST = 1.3, 0.018, 4.57  # yaprakların doğal düzensizliği
GLOW_STRENGTH = 0.86

OPAL_COLORS = ((255, 150, 205), (196, 150, 255), (120, 190, 255), (150, 226, 232), (255, 196, 160))
OPAL_SHARE, OPAL_HUE = 0.46, 0.727  # opal renk geçişinin kayması
OPAL_SPREAD = (0.85, 0.28, 0.16)
OPAL_SHEEN, OPAL_SHEEN_SHARPNESS = 0.34, 5

VEINS, FINE_VEINS = 0.21, 0.048
VEIN_LIGHT, VEIN_DARK, VEIN_FOLD = 0.50, 0.44, 0.19
RUFFLE = 2.4
RIM_WIDTH = (1.4, 5.5)
RIM_LIGHT = 0.62
RIM_COLOR = (244, 240, 255)
SHADOW = 0.62

SPARKLES, AIR_SPARKLES = 52, 34
SPARKLE_REACH = (8.0, 24.0)
SPARKLE_WIDTH = 0.85
SPARKLE_LIGHT = 2.6
SPARKLE_SHARPNESS = 7.0
SPARKLE_COLORS = ((255, 244, 250), (222, 232, 255), (255, 226, 244))

STEM_DARK, STEM_BODY, STEM_SHINE = (26, 34, 12), (86, 104, 38), (176, 182, 104)
STEM_RIM = (96, 190, 168)
STEM_NECK = (214, 158, 52)
STEM_FADE = (945.0, 850.0)
STEMS = (
    (((221, 419), (280, 496), (312, 600), (302, 720), (291, 830), (306, 950)), 8.0),
    (((306, 298), (306, 400), (309, 480), (342, 660), (362, 780), (362, 950)), 8.6),
    (((404, 600), (440, 672), (447, 750), (434, 860), (402, 950)), 7.6),
    (((280, 769), (302, 826), (322, 880), (342, 950)), 8.2),
)
LEAF = (((352, 950), (366, 950), (388, 950)), ((330, 880), (352, 880), (385, 880)), ((324, 812), (331, 780), (350, 815)))
LEAF_COLORS = ("030806 040c0a 030a08 030a08 030806 0e2a1e 164030 12382a 0e3428 0c302c "
               "1c4428 2a6644 1f5a42 17504a 1a6458 5a5a30 3c8a5c 4ca084 48a898 64c0b0")

FLOWERS = (
    ((280, 778), (
        (((260, 782), (266, 776)), ((190, 775), (195, 752)), ((120, 757), (130, 735), (140, 715)),
         ((95, 737), (76, 716), (72, 700), (80, 692), (90, 682), (102, 681), (114, 690), (126, 704))),
        (((284, 776), (290, 772)), ((270, 700), (295, 705), (312, 735)), ((250, 620), (290, 640), (332, 700)),
         ((240, 590), (240, 582), (250, 582), (278, 598), (305, 622), (340, 660), (342, 682))),
        (((276, 772), (284, 772)), ((225, 725), (250, 710), (268, 700)), ((185, 690), (210, 655), (242, 640)),
         ((162, 683), (156, 658), (160, 625), (173, 599), (190, 591), (200, 592), (209, 575), (228, 581), (242, 592))),
        (((279, 774), (286, 774)), ((264, 720), (280, 715), (294, 720)), ((250, 655), (270, 655), (293, 675)),
         ((236, 593), (250, 600), (268, 620), (280, 622), (287, 637))),
        (((270, 786), (275, 780)), ((222, 808), (215, 797), (213, 782)), ((170, 805), (165, 780), (170, 750)),
         ((140, 803), (122, 792), (115, 777), (120, 762), (116, 735), (119, 712), (130, 701))),
        (((272, 781), (281, 778)), ((215, 785), (235, 755), (264, 738)), ((165, 750), (205, 720), (259, 712)),
         ((127, 712), (140, 698), (150, 684), (166, 684), (200, 668), (220, 673), (245, 678), (260, 692))),
    )),
    ((228, 426), (
        (((232, 420), (238, 415)), ((225, 355), (240, 350), (254, 350)), ((205, 270), (225, 268), (253, 290)),
         ((180, 230), (165, 213), (150, 197), (163, 201), (180, 204), (198, 213), (228, 246))),
        (((232, 420), (238, 418)), ((245, 385), (255, 385), (263, 383)), ((254, 345), (270, 345), (284, 345)),
         ((254, 318), (272, 306), (296, 312))),
        (((222, 425), (228, 420)), ((170, 350), (190, 340), (205, 330)), ((140, 310), (155, 282), (182, 270)),
         ((118, 290), (115, 272), (119, 250), (134, 241), (142, 228), (156, 224), (167, 231), (177, 240))),
        (((212, 432), (222, 428)), ((160, 434), (163, 420), (170, 406)), ((105, 427), (105, 400), (112, 368)),
         ((60, 405), (47, 392), (48, 365), (43, 352), (51, 340), (48, 318), (55, 304), (65, 308))),
        (((215, 430), (226, 424)), ((165, 414), (180, 392), (202, 385)), ((105, 366), (125, 345), (150, 335), (174, 345)),
         ((65, 314), (62, 298), (72, 288), (88, 281), (116, 286), (140, 286), (169, 299), (168, 320))),
        (((222, 425), (232, 420)), ((186, 382), (205, 365), (222, 355), (243, 362)), ((160, 350), (185, 312), (210, 290), (233, 305)),
         ((154, 336), (168, 302), (168, 270), (166, 238), (180, 227), (195, 232), (212, 255))),
        (((200, 434), (210, 431)), ((150, 442), (150, 432), (150, 424)), ((100, 452), (95, 432), (100, 418)),
         ((62, 466), (45, 455), (28, 438), (20, 418), (26, 403), (42, 399), (62, 408))),
        (((215, 438), (222, 430)), ((186, 473), (180, 450), (186, 419)), ((130, 490), (115, 465), (122, 435)),
         ((92, 497), (62, 492), (46, 485), (52, 472), (70, 455), (92, 440))),
    )),
    ((306, 308), (
        (((296, 303), (312, 303)), ((268, 250), (285, 250), (305, 250)), ((238, 190), (270, 185), (303, 185)),
         ((216, 132), (222, 95), (240, 66), (262, 54), (280, 48), (300, 58), (301, 82), (314, 94), (316, 114))),
        (((290, 306), (300, 306)), ((238, 266), (255, 262), (265, 260)), ((193, 211), (210, 200), (228, 198)),
         ((168, 145), (165, 112), (170, 98), (177, 89), (180, 104), (190, 108), (206, 128))),
        (((309, 310), (318, 310)), ((345, 272), (370, 276), (402, 280)), ((382, 200), (405, 205), (425, 212), (448, 215)),
         ((400, 150), (417, 122), (430, 118), (439, 111), (447, 119), (459, 106), (472, 113), (478, 135), (473, 165))),
        (((306, 309), (317, 307)), ((300, 250), (325, 252), (345, 255), (369, 266)),
         ((282, 200), (315, 185), (350, 180), (385, 185), (401, 195)),
         ((273, 180), (274, 150), (300, 128), (335, 98), (365, 82), (383, 66), (402, 85), (417, 122), (414, 155))),
        (((294, 308), (306, 306)), ((238, 266), (258, 260), (275, 256), (296, 262)), ((198, 206), (215, 195), (240, 195), (268, 206)),
         ((188, 158), (190, 140), (205, 126), (222, 128), (243, 130), (262, 143), (268, 160))),
        (((300, 308), (311, 305)), ((262, 265), (285, 262), (305, 265), (324, 291)), ((253, 224), (270, 222), (297, 228), (332, 276)),
         ((262, 196), (272, 187), (283, 192), (300, 200), (315, 215), (327, 232), (331, 258))),
    )),
    ((405, 606), (
        (((380, 604), (390, 590)), ((320, 592), (330, 570), (350, 553)), ((275, 569), (290, 540), (327, 518)),
         ((257, 542), (247, 515), (250, 498), (259, 488), (262, 502), (281, 492), (290, 478), (302, 474), (315, 488))),
        (((415, 575), (455, 585)), ((425, 500), (450, 500), (475, 520), (495, 548)), ((422, 440), (455, 435), (485, 455), (512, 500)),
         ((418, 404), (428, 391), (448, 385), (462, 380), (482, 389), (502, 418), (515, 450), (517, 478))),
        (((385, 590), (425, 590)), ((346, 540), (380, 525), (410, 520), (432, 530)), ((317, 485), (355, 455), (395, 455), (438, 470)),
         ((297, 452), (296, 437), (318, 428), (316, 405), (332, 386), (360, 376), (385, 391), (408, 408), (428, 411), (441, 436))),
        (((456, 580), (478, 576)), ((465, 550), (480, 547), (495, 547)), ((483, 510), (492, 505), (505, 505)),
         ((484, 470), (486, 450), (494, 438), (506, 444), (512, 466))),
        (((402, 612), (455, 588)), ((386, 636), (425, 640), (470, 622), (494, 573)),
         ((368, 651), (415, 657), (480, 650), (520, 610), (525, 555)),
         ((356, 661), (380, 661), (404, 676), (425, 672), (460, 665), (490, 671), (532, 655), (544, 630), (550, 604), (541, 578), (541, 545))),
        (((440, 604), (452, 576)), ((462, 625), (470, 600), (484, 573)), ((490, 621), (495, 595), (505, 560)),
         ((516, 605), (530, 585), (537, 560), (526, 543))),
        (((497, 611), (502, 610)), ((496, 570), (529, 572)), ((519, 541), (541, 541)), ((531, 512), (551, 512)),
         ((534, 495), (543, 487), (550, 500))),
        (((355, 661), (378, 660), (398, 666), (412, 678), (430, 671)), ((345, 674), (370, 681), (398, 685), (420, 680), (432, 672))),
        (((310, 667), (325, 669), (345, 663), (358, 656)), ((309, 673), (318, 682), (338, 682), (360, 668))),
        (((385, 611), (396, 621)), ((345, 608), (355, 628), (368, 628)), ((312, 602), (325, 645), (352, 645)),
         ((310, 640), (313, 655), (308, 669), (325, 670), (345, 664), (355, 651))),
        (((395, 618), (402, 612)), ((350, 620), (355, 600), (368, 574)), ((305, 614), (308, 590), (332, 555)),
         ((280, 600), (276, 592), (281, 580), (270, 570), (275, 557), (285, 569), (300, 566), (320, 550))),
        (((396, 619), (408, 616)), ((366, 607), (376, 597), (390, 592)), ((333, 580), (342, 570), (356, 563)),
         ((320, 563), (318, 553), (330, 545), (340, 540))),
        (((405, 618), (425, 619)), ((383, 593), (410, 590), (430, 595), (452, 604)), ((352, 567), (390, 560), (425, 565), (463, 583)),
         ((331, 547), (331, 536), (340, 532), (361, 538), (384, 528), (402, 538), (428, 542), (441, 540), (463, 562))),
    )),
)
STAMEN_FLOWER, STAMEN_LAYER = 3, 4
STAMENS = (
    (((406, 562), (398, 534), (389, 506)), 4.6, (150, 92, 8), (240, 168, 40)),
    (((402, 560), (394, 535), (382, 519)), 2.8, (170, 90, 10), (250, 170, 60)),
    (((436, 560), (434, 534), (440, 503)), 4.4, (166, 80, 8), (252, 160, 40)),
    (((446, 566), (456, 547), (466, 534)), 3.2, (170, 104, 20), (255, 204, 84)),
    (((414, 566), (413, 540), (411, 515)), 9.5, (112, 104, 10), (222, 208, 62)),
    (((405, 532), (402, 521), (402, 510)), 5.6, (128, 124, 14), (236, 228, 96)),
    (((418, 532), (421, 522), (420, 512)), 5.4, (128, 124, 14), (228, 218, 84)),
    (((411, 527), (411, 515), (412, 504)), 6.4, (140, 134, 20), (250, 244, 138)),
)
PETAL_COLORS = (
    "2e3851 353f5c 41466b 504b78 5c4c7f 2a354a 313d58 42486e 574d7e 634c83 2d3141 2c334c 464774 5d4d80 6b4b86 2a334c 3e5479 525682 6c4d8c 49315a",
    "423421 595337 706847 525a3c 5e7360 4f454a 5a4b59 584b5b 52494f 4f4556 483f57 3c344b 3b3141 44354a 442a44 564b62 484056 3b3847 39283d 28212f",
    "554257 533951 563b54 695052 6b4f55 434c6a 4c455d 5a4c56 675258 5d3c5d 405370 3a4b6a 493c5e 5a4c6d 5f3f6b 475b78 515f81 666495 6d539f 594162",
    "524450 615747 5d3f26 62482c 746943 845344 7c4942 784642 71414c 624357 51334f 513d57 5f3d58 64375d 62335f 4a2f46 524357 5d4056 60445d 503e55",
    "809094 617580 545e68 5b606a 535c67 4f5669 523a56 544253 4d2f44 522d3b 8792a2 585876 392d4d 402643 4f2544 778595 3a4353 313447 342b43 3c3047",
    "596470 504b50 503f44 4e403e 483334 5a3e4d 4a3445 462541 4b253a 4e3546 45334a 422943 3e2b49 453556 483d58 353449 404159 413e5b 42455c 423e57",
    "a3815e 886c41 c3a365 cea672 c8987c 927481 89677b 835e77 b08088 b18582 8a8599 817281 8b7182 966e86 976776 4f5160 acaec9 dccedc a48d9d 946877",
    "806f55 2d2517 524232 796059 6a4e4e b99b75 ac9076 9a8270 785e5a 3a2928 ac7b78 ad787e a27377 966c73 955d6d 584a51 7a636e 956477 935771 815760",
    "91a1af 8b9aaa 8694a7 8392a6 8391a6 9aaab6 909ea9 8392a2 7f8fa3 8290a7 acbcc8 a5b1b8 7f8e9e 7d90a7 8a95b0 aabfcd 9dbac6 a2aac2 b4b2c7 c9c8cd",
    "d1a095 d5a697 dfae93 ae7844 8f5716 ca9c9a c79f99 e4ae91 efb783 dea587 a49eb0 b49fac b38e96 ba7c88 c4a29c 677289 7ca5bc 7f8fa1 948499 aca2a7",
    "dea277 d57a1e d38c25 af7f38 836838 dba286 dfa28e e3a38c edb293 eab38c b98a89 bb9798 b99ca2 a99ba0 a89ea1 9f8b94 989294 9b9a97 a8a3a1 aaa5a6",
    "a9744c 997052 957654 998056 a28759 90737a 84606e 85636a 856f70 765c76 adaeb4 969198 7c7d86 797581 6b5f77 b1afb2 9aa3a7 9baab7 a195ab 827287",
    "a69da1 b6a8a9 c0a8a7 caa5a1 cda29c 97949a aca5a6 c2b3b4 c4a4a3 cfa19a 6d7788 959091 b0a19c 8a819b d0b3b4 5d6d8b 848ba0 9f91af 9d99b5 7d7b93",
    "756a48 7f6e49 904610 924416 9d5d26 8a6f6d 93575f 9a6069 8e6c75 9d707a 775c5f 5a4b63 5a516b 715a73 a89ca6 656475 5a6477 646072 9c919b c3b5b7",
    "acb0bb adb1bb acb1bb aab0bc a6afbd aaadbb afb1ba aaa9ae a9afbb a5aebf 98a0b6 b9b7be aaa8ad aab2c3 a0abc0 9c9dc3 acb0bf aab2bf 9aaabe 8f96aa",
    "9b763b 98765d 997b8a 8e7693 83759a 897081 997887 987b98 7e6d9b 776f9a a98493 b0919e 81699f 79679a 6f7399 9d96b9 75709f 756d9a 786b9c 5b7388",
    "ac9440 d7b442 c49541 c38546 ba8f6d c08a7a c7928f 9d5077 a36b7e 927692 b4749b b06493 b47292 b97c8f 8b6983 b8a5bb c4b2c3 b8a7b5 b6a8b5 9a8493",
    "9d6510 95853a c6aa62 e9bd71 e8b92e cbb1a9 d1aea6 ceb09b cca79c cd9793 d3beb9 c8b5b3 ba949b bb909e b26697 ddccc7 ccc1c0 aa7ea8 a662a3 bfbcc7",
    "a26843 9d6141 9c6441 9a7b71 928888 94616c 9b8787 ab9f9d 9a9598 858489 9b7a7f 7c6876 857471 828a8f 848484 7d93a2 7c8f94 879196 84979c 7f8d8f",
    "995d39 9c6233 9e693a 9b7557 a8b579 a9958f ad9c99 b09d96 af8f8a b49286 8c8486 988e8a b1a5a4 c1b5ad af9b9b 939092 9a9a99 d8cec8 e4d3ca d7b9a8",
    "66626b 635d67 5f5660 61525e 695563 66636d 69656d 5b515c 63535d 745c6a 525465 6a5b67 535562 584e60 785e6d 645f70 596276 586576 5d6776 5c5b5c",
    "b98877 c48a68 c8a38f c49886 b88b7a ad8c9a ae8a8e b79c94 ac7e7b 4e4140 9e909f 9f909a 9f969e 8e8a95 96828d 7a95a1 a8a8a9 b2b0b3 919fa5 84818c",
    "9e7672 ac7f74 b6877d c19b89 c6a08b 947172 b48472 ba8a84 b08b95 c59e92 7a6f77 9b7a8d a7778f 9f879f 98849f 7d878c 967f88 978191 8a97a8 9396a9",
    "d5b5ad d3a19d d09a8e d69082 e6a17e d1b4a7 d1afa5 caa89e c69490 d7aa9e c7b3ac c2a8a2 b19893 ab8b87 9c778d aa9a9a a8a7ae 9ea2ad 8d8493 ad7b98",
    "9c3c1a 973824 954c34 934f39 8d4a47 854337 8a5040 8a4847 875166 813f60 6c3d49 774d55 824674 7b446f 61546e 674251 6b5164 97839a 7d7a8b 536273",
    "9e5947 a76366 a86566 c07647 d3937d 916465 935e55 99604f c2754a 927980 86496f 98777c a6908a b7a193 997f80 714473 8a7286 786b7f 565f67 6f6b70",
    "a18687 a48a8b a2878d 98798c 94738c ab9596 c9b7a9 c7b5a3 beae9e 897d7c b9b5a8 bab4a7 b1aba2 a39d99 c0bebe c7c7c4 a8a39e b8afad e5e1df 686868",
    "5e3d55 4a4b57 665158 524d64 645866 493752 423e52 4f4659 5f637a 726c71 462e4f 4c3053 4b3956 7c8da0 a19f9d 282d22 4a3443 757980 87969f acaca7",
    "42263a 494e5d 465464 4b6169 473341 432d40 472a39 3f3247 413954 553f55 492e3d 48293a 492c40 3e3949 43304c 4c2c3b 4f3648 4f3b54 302e33 422e50",
    "5e2740 65273b 76141b 511118 622b1e 51243c 58253f 582744 593144 5c2435 442b44 402b3d 3f2d46 4a415a 4c4054 4a3851 513b58 475063 4c5b69 4c6262",
    "801417 91343d 85394f 823d56 803f57 6a2642 77294a 833c58 874156 7e4459 603154 693354 6a415b 72475e 704754 5a4559 62475a 745a6d 6b5c6a 61515c",
    "923229 9e3f27 a64624 ab4e2c a35235 84485a 87585c 9f5943 985441 945446 904752 914a56 8e6767 8d6463 8f6363 8c575f 896164 876467 896d70 896769",
    "a03f2e ad464b ae5156 ae575e 9e4f3f a36263 b58994 aa8695 ac7489 b56579 ada39e bba8ad b9aeb2 b79ba2 b28698 968e8d c6c1bd afa3b6 b8aaae bea5a6",
)

BLOOM_SCALE = 4
BLOOM_RADII = (2, 6, 18)
BLOOM_GAINS = (0.24, 0.20, 0.15)
BLOOM_THRESHOLD = 0.34
BLOOM_CEILING = 1.0
BLOOM_TINT = (0.94, 0.80, 1.0)

NONE_M, PETAL_M, POLLEN_M, STEM_M, LEAF_M, SPARK_M = range(6)
WORDS = {
    PETAL_M: "opaltulippetalbloom",
    POLLEN_M: "pollen",
    STEM_M: "stem",
    LEAF_M: "leaf",
    SPARK_M: "*+\u00b7",
}
EDGE_CHARS = "/\\|_-=()[]<>^v~'`\",.:;+*LJTYV7rjilcoxzbdpq"
LUMA = np.array([0.30, 0.59, 0.11], np.float32)
SHINE, ALPHA, OPAL, ALONG = 3, 4, 5, 6
CHANNELS = 7
TAU = 2 * math.pi


def tone(color) -> np.ndarray:
    return np.array(color, np.float32) / 255.0


def smoothstep(low, high, value):
    t = np.clip((value - low) / (high - low), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mix(first, second, amount) -> np.ndarray:
    amount = np.asarray(amount, np.float32)
    return first + (second - first) * amount[..., None]


def rotation(angle: float) -> np.ndarray:
    c, s = math.cos(angle), math.sin(angle)
    return np.array([[c, -s], [s, c]])


def spline(points, t: np.ndarray) -> np.ndarray:
    points = np.asarray(points, np.float32)
    padded = np.concatenate([2 * points[:1] - points[1:2], points, 2 * points[-1:] - points[-2:-1]])
    place = np.clip(t, 0.0, 1.0) * (len(points) - 1)
    index = np.minimum(place.astype(np.int64), len(points) - 2)
    f = (place - index).astype(np.float32).reshape(-1, *[1] * (points.ndim - 1))
    a, b, c, d = (padded[index + k] for k in range(4))
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def patch(rows, u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return spline(np.stack([spline(row, 0.5 + 0.5 * v) for row in rows]), u)


def color_surface(text: str, u: np.ndarray, v: np.ndarray) -> np.ndarray:
    table = np.array([tone(tuple(bytes.fromhex(word))) for word in text.split()]).reshape(4, 5, 3)
    return np.clip(spline(np.stack([spline(row, 0.5 + 0.5 * v) for row in table]), u), 0, 1)


def sideways(line: np.ndarray) -> np.ndarray:
    along = np.gradient(line, axis=0)
    side = np.stack([-along[:, 1], along[:, 0]], -1)
    return side / np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-6)


def box_blur(image: np.ndarray, radius: int, axis: int) -> np.ndarray:
    pad = [(0, 0)] * image.ndim
    pad[axis] = (radius + 1, radius)
    total = np.cumsum(np.pad(image, pad), axis=axis, dtype=np.float32)
    size, width = image.shape[axis], 2 * radius + 1
    high = np.take(total, np.arange(width, width + size), axis=axis)
    return ((high - np.take(total, np.arange(size), axis=axis)) / width).astype(np.float32)


def soft_blur(image: np.ndarray, radius: int) -> np.ndarray:
    for _ in range(3):
        image = box_blur(box_blur(image, radius, 0), radius, 1)
    return image


def streaks(v: np.ndarray, u: np.ndarray, spacing: float, rng: np.random.Generator) -> np.ndarray:
    count = math.ceil(2 / spacing) + 4
    levels = (rng.uniform(0.25, 1, (2, count)) * np.sign(rng.uniform(-1, 1, count))).astype(np.float32)
    place = (v + 1) / spacing + 1 + 0.35 * np.sin(2.6 * u + rng.uniform(0, TAU))
    index = np.clip(place.astype(np.int64), 0, count - 2)
    f = smoothstep(0, 1, place - index)
    first, second = (row[index] + (row[index + 1] - row[index]) * f for row in levels)
    return first + (second - first) * smoothstep(0.2, 0.9, u)


class Sprite:
    def __init__(self, image: np.ndarray, kind: np.ndarray, low, detail: float):
        self.height, self.width = kind.shape
        self.image = image.reshape(-1, CHANNELS)
        self.kind = kind.reshape(-1)
        solid = self.image[:, ALPHA] > 0
        self.seen = solid.copy()
        self.seen[:-self.width - 1] |= solid[self.width + 1:]
        self.low = np.asarray(low, np.float32)
        self.high = self.low + np.array([self.width, self.height]) / detail
        self.detail = detail


class Parts:
    def __init__(self):
        self.items = []

    def add(self, position, color, shine, opal, along, kind: int, alpha=1.0) -> None:
        position = position.astype(np.float32)
        layer = np.empty((*position.shape[:-1], CHANNELS), np.float32)
        layer[..., :3] = color
        for channel, value in ((SHINE, shine), (ALPHA, alpha), (OPAL, opal * alpha), (ALONG, along * alpha)):
            layer[..., channel] = value
        self.items.append((position.reshape(-1, 2), layer.reshape(-1, CHANNELS), np.full(position.size // 2, kind, np.uint8)))

    def sprite(self, detail: float, shadow: float) -> Sprite:
        position, layer, kind = (np.concatenate(part) for part in zip(*self.items))
        low = np.floor(position.min(axis=0) - 10)
        size = np.ceil((position.max(axis=0) + 10 - low) * detail).astype(np.int64)
        fine = size * SUPERSAMPLE
        cell = ((position - low) * detail * SUPERSAMPLE).astype(np.int64)
        flat = cell[:, 1] * fine[0] + cell[:, 0]
        image = np.zeros((fine[0] * fine[1], CHANNELS), np.float32)
        image[flat] = layer
        kinds = np.zeros(fine[0] * fine[1], np.uint8)
        kinds[flat] = kind
        image = image.reshape(size[1], SUPERSAMPLE, size[0], SUPERSAMPLE, CHANNELS).mean(axis=(1, 3))
        kinds = kinds.reshape(size[1], SUPERSAMPLE, size[0], SUPERSAMPLE).max(axis=(1, 3))
        near = soft_blur(image[..., [OPAL, ALONG, ALPHA]], max(1, round(2.4 * detail)))
        extra = (1 - image[..., ALPHA]) * near[..., 2] * shadow
        image[..., [OPAL, ALONG]] += extra[..., None] * near[..., :2] / np.maximum(near[..., 2:], 1e-3)
        image[..., ALPHA] += extra
        return Sprite(image, kinds, low, detail)


def mesh_axes(rows, density: float) -> tuple[np.ndarray, np.ndarray]:
    rough = patch(rows, np.linspace(0, 1, 60), np.linspace(-1, 1, 60))
    down, across = (np.linalg.norm(np.diff(rough, axis=axis), axis=2).max() * 59 * density for axis in (0, 1))
    return (np.linspace(0, 1, math.ceil(down) + 8, dtype=np.float32),
            np.linspace(-1, 1, math.ceil(across) + 8, dtype=np.float32))


def build_petal(rows, colors: str, origin, rng: np.random.Generator, detail: float, kind: int = PETAL_M) -> Sprite:
    along, across = mesh_axes(rows, 1.15 * detail * SUPERSAMPLE)
    place = patch(rows, along, across)
    u, v = np.meshgrid(along, across, indexing="ij")
    length = np.linalg.norm(np.gradient(place, axis=0), axis=2).sum(axis=0)
    ruffle = sum(np.sin(f * across + p) for f, p in zip((7.0, 12.0, 19.0), rng.uniform(0, TAU, 3))) / 2
    lift = np.gradient(place, axis=0) / np.maximum(np.linalg.norm(np.gradient(place, axis=0), axis=2, keepdims=True), 1e-6)
    place = place + lift * (RUFFLE * min(1.0, float(np.median(length)) / 80) * ruffle * u ** 6)[..., None]
    half = 0.5 * np.linalg.norm(np.gradient(place, axis=1), axis=2).sum(axis=1)
    wide = 100.0 / max(float(np.median(half)), 12.0)
    fold = streaks(v, u, min(0.7, VEINS * wide), rng)
    fine = streaks(v, u, min(0.5, FINE_VEINS * wide), rng)
    spread = smoothstep(0.05, 0.30, u)
    bright, dark = (np.clip(side * fine, 0, 1) ** 1.5 * spread for side in (1, -1))
    color = color_surface(colors, along, across)
    color = color * (1 + VEIN_FOLD * fold * spread + VEIN_LIGHT * bright - VEIN_DARK * dark)[..., None]
    color = color + 0.10 * bright[..., None] * color.mean(axis=2, keepdims=True)
    wave = 0.5 + 0.5 * np.sin(5.3 * v + rng.uniform(0, TAU)) * np.sin(3.1 * v + 2.2 * u + rng.uniform(0, TAU))
    width = RIM_WIDTH[0] + (RIM_WIDTH[1] - RIM_WIDTH[0]) * wave ** 2
    inset = (1 - u) * length[None] / width
    top = smoothstep(1.0, 0.35, inset)
    side = smoothstep(1.0, 0.35, (1 - np.abs(v)) * half[:, None] / RIM_WIDTH[0]) * smoothstep(0.1, 0.45, u)
    rim = np.maximum(top, 0.75 * side)
    shine = RIM_LIGHT * rim * (0.30 + 0.85 * np.sqrt(color.max(axis=2)))
    color = color * (1 - 0.16 * smoothstep(5.0, 2.0, inset) * (1 - rim))[..., None]
    opal = OPAL_SPREAD[0] * u + OPAL_SPREAD[1] * v + OPAL_SPREAD[2] * fold + rng.random()
    fade = smoothstep(*STEM_FADE, place[..., 1]) if kind == LEAF_M else 1.0
    if kind == LEAF_M:
        color, shine = color * fade[..., None], shine * fade
    parts = Parts()
    parts.add(place - np.asarray(origin, np.float32), color, shine, opal, u, kind, fade)
    return parts.sprite(detail, SHADOW)


def tube(points, size, t: np.ndarray, v: np.ndarray) -> np.ndarray:
    line = spline(points, t)
    return line[:, None] - sideways(line)[:, None] * (size[:, None] * v)[..., None]


def build_stem(points, width: float, rng: np.random.Generator, detail: float) -> Sprite:
    density = 1.15 * detail * SUPERSAMPLE
    t = np.linspace(0, 1, math.ceil(800 * density), dtype=np.float32)
    v = np.linspace(-1, 1, math.ceil(2.4 * width * density), dtype=np.float32)
    place = tube(points, width * (0.88 + 0.28 * smoothstep(0.06, 0.0, t) + 0.12 * smoothstep(0.4, 0.1, t)), t, v)
    u = np.broadcast_to((1 - t)[:, None], place.shape[:2])
    grain = streaks(np.broadcast_to(v, u.shape), u, 0.24, rng)
    lit = np.clip(0.18 + 0.55 * np.exp(-((v + 0.25) / 0.42) ** 2) + 0.20 * grain, 0, 1)
    lit = lit * (0.35 + 0.65 * np.sqrt(np.clip(1 - v ** 2, 0, 1)))
    color = mix(tone(STEM_DARK), tone(STEM_BODY), smoothstep(0.0, 0.5, lit))
    color = mix(color, tone(STEM_SHINE), smoothstep(0.45, 1.0, lit))
    color = mix(color, tone(STEM_NECK) * (0.35 + 0.75 * lit[..., None]), 0.85 * np.broadcast_to(smoothstep(0.07, 0.0, t)[:, None], u.shape))
    edge = np.broadcast_to(smoothstep(0.72, 0.95, v) + 0.5 * smoothstep(0.80, 0.97, -v), u.shape)
    fade = smoothstep(*STEM_FADE, place[..., 1])
    color = mix(color, tone(STEM_RIM), 0.70 * edge) * fade[..., None]
    parts = Parts()
    parts.add(place, color, 0.0, 0.0, u, STEM_M, fade)
    return parts.sprite(detail, 0.4)


def build_stamens(origin, detail: float) -> Sprite:
    parts = Parts()
    density = 1.15 * detail * SUPERSAMPLE
    for points, width, dark, light in STAMENS:
        t = np.linspace(0, 1, math.ceil(70 * density), dtype=np.float32)
        v = np.linspace(-1, 1, math.ceil(2.4 * width * density), dtype=np.float32)
        cap = min(0.6, width / math.dist(points[0], points[-1]))
        size = width * np.sqrt(np.clip(1 - np.clip((t - 1 + cap) / cap, 0, 1) ** 2, 0.004, 1)) * (0.80 + 0.20 * smoothstep(0.3, 0.8, t))
        shade = 0.25 + 0.75 * np.exp(-((v + 0.3) / 0.5) ** 2) * (0.35 + 0.65 * t[:, None])
        shade = np.clip(shade * (0.5 + 0.5 * np.sqrt(np.clip(1 - v ** 2, 0, 1))), 0, 1)
        parts.add(tube(points, size, t, v) - np.asarray(origin, np.float32), mix(tone(dark), tone(light), shade),
                  0.35 * smoothstep(0.75, 1.0, shade), 0.0, t[:, None], POLLEN_M)
    return parts.sprite(detail, SHADOW)


def opal_palette() -> tuple[np.ndarray, np.ndarray]:
    colors = np.stack([tone(color) for color in OPAL_COLORS])
    colors = colors / (colors @ LUMA)[:, None]
    step = np.arange(256) / 256
    spot = (step - OPAL_HUE) % 1.0 * len(colors)
    index = spot.astype(np.int64) % len(colors)
    tint = mix(colors[index], colors[(index + 1) % len(colors)], smoothstep(0, 1, spot % 1.0))
    wave = 0.5 + 0.5 * np.cos(TAU * (step - 2 * OPAL_HUE))
    return tint.astype(np.float32), (1 + OPAL_SHEEN * wave ** OPAL_SHEEN_SHARPNESS).astype(np.float32)


class Petal:
    def __init__(self, rows, colors: str, base, rng: np.random.Generator, detail: float):
        self.sprite = build_petal(rows, colors, base, rng, detail)
        middle = np.mean(rows[-1], axis=0) - np.asarray(base)
        angle = math.atan2(middle[1], middle[0])
        wobble = PETAL_TWIST + rng.uniform(0, TAU)
        tilt = math.radians(PETAL_TILT) * math.sin(wobble)
        wide = 1 + PETAL_SIZE * math.sin(wobble)
        long = 1 + 0.5 * PETAL_SIZE * math.sin(wobble + 1.2)
        self.matrix = rotation(angle + tilt) @ np.diag([long, wide]) @ rotation(-angle)


class Scene:
    def __init__(self, width: int, height: int):
        self.width, self.height = width, height
        self.k = width / (FRAME_WIDTH * VIEW_WIDTH)
        self.shift = np.array([width / 2, height / 2], np.float32) - np.array(CAMERA_CENTER, np.float32) * self.k
        detail = self.k * SPRITE_DETAIL
        self.stems = [build_stem(points, size, np.random.default_rng((SEED, i)), detail) for i, (points, size) in enumerate(STEMS)]
        self.leaf = build_petal(LEAF, LEAF_COLORS, (0, 0), np.random.default_rng((SEED, 50)), detail, LEAF_M)
        self.flowers, number = [], 0
        for base, petals in FLOWERS:
            group = []
            for rows in petals:
                rng = np.random.default_rng((SEED, 100 + number))
                group.append(Petal(rows, PETAL_COLORS[number], base, rng, detail))
                number += 1
            self.flowers.append(group)
        self.stamens = build_stamens(FLOWERS[STAMEN_FLOWER][0], detail)
        self.tint, self.sheen = opal_palette()
        self._build_sparkles(np.random.default_rng((SEED, 10)))

    def _build_sparkles(self, rng: np.random.Generator) -> None:
        count = SPARKLES + AIR_SPARKLES
        self.sparkle_flower = np.arange(count) % len(FLOWERS)
        self.sparkle_offset = np.zeros((count, 2))
        for number, owner in enumerate(self.sparkle_flower):
            base, petals = FLOWERS[owner]
            rows = petals[rng.integers(len(petals))]
            u = rng.choice([1.0, rng.uniform(0.45, 0.95)]) if number < SPARKLES else 1.0
            spot = patch(rows, np.array([u]), np.array([rng.uniform(-0.9, 0.9)]))[0, 0] - np.array(base)
            if number >= SPARKLES:
                spot = spot * rng.uniform(1.12, 1.5) + rng.normal(0, 14, 2)
            self.sparkle_offset[number] = spot
        self.sparkle_light = rng.random(count) ** SPARKLE_SHARPNESS
        self.sparkle_reach = SPARKLE_REACH[0] + (SPARKLE_REACH[1] - SPARKLE_REACH[0]) * rng.random(count) ** 1.8
        self.sparkle_color = np.stack([tone(color) for color in SPARKLE_COLORS])[rng.integers(0, len(SPARKLE_COLORS), count)]

    def stamp(self, sprite: Sprite, place, matrix=None, bend=None) -> None:
        matrix = np.eye(2) if matrix is None else matrix
        corners = np.array([[x, y] for x in (sprite.low[0], sprite.high[0]) for y in (sprite.low[1], sprite.high[1])])
        turned = corners @ matrix.T
        slack = np.array([24.0 if bend else 1.0, 1.0])
        origin = np.asarray(place, np.float32) * self.k + self.shift
        low = np.floor(origin + (turned.min(axis=0) - slack) * self.k).astype(np.int64)
        high = np.ceil(origin + (turned.max(axis=0) + slack) * self.k).astype(np.int64)
        left, top = max(0, low[0]), max(0, low[1])
        right, bottom = min(self.width, high[0]), min(self.height, high[1])
        if left >= right or top >= bottom:
            return
        x = ((np.arange(left, right) + 0.5 - origin[0]) / self.k).astype(np.float32)[None]
        y = ((np.arange(top, bottom) + 0.5 - origin[1]) / self.k).astype(np.float32)[:, None]
        if bend:
            x = x - bend(y)
        back = np.linalg.inv(matrix).astype(np.float32)
        sx = (back[0, 0] * x + back[0, 1] * y - sprite.low[0]) * sprite.detail - 0.5
        sy = (back[1, 0] * x + back[1, 1] * y - sprite.low[1]) * sprite.detail - 0.5
        inside = np.flatnonzero((sx >= 0) & (sy >= 0) & (sx < sprite.width - 1) & (sy < sprite.height - 1))
        sx, sy = sx.ravel()[inside], sy.ravel()[inside]
        ix, iy = sx.astype(np.int64), sy.astype(np.int64)
        base = iy * sprite.width + ix
        seen = sprite.seen.take(base)
        base, inside = base[seen], inside[seen]
        if not len(base):
            return
        fx, fy = (sx - ix)[seen, None].astype(np.float32), (sy - iy)[seen, None].astype(np.float32)
        image = sprite.image
        value = image.take(base, axis=0)
        value += (image.take(base + 1, axis=0) - value) * fx
        lower = image.take(base + sprite.width, axis=0)
        lower += (image.take(base + sprite.width + 1, axis=0) - lower) * fx
        value += (lower - value) * fy
        kind = sprite.kind[base + (fx[:, 0] > 0.5) + sprite.width * (fy[:, 0] > 0.5)]
        columns = right - left
        self._blend(value, kind, (inside // columns + top) * self.width + inside % columns + left, )

    def _blend(self, value: np.ndarray, kind: np.ndarray, target: np.ndarray) -> None:
        alpha = value[:, ALPHA]
        under = np.maximum(alpha, 1e-3)
        color, along = value[:, :3], value[:, ALONG] / under
        if kind.max() == PETAL_M:
            place = ((value[:, OPAL] / under) % 1.0 * 256).astype(np.int64) % 256
            tinted = (color @ LUMA)[:, None] * self.tint.take(place, axis=0)
            color = mix(color, tinted, OPAL_SHARE * smoothstep(0.12, 0.5, along))
            color = color * (1 + (self.sheen.take(place) - 1) * smoothstep(0.1, 0.4, along))[:, None]
        color = color + value[:, SHINE, None] * tone(RIM_COLOR)
        shown = kind > NONE_M
        result = self.image.take(target, axis=0)
        result *= 1 - alpha[:, None]
        result += color
        self.image[target] = result
        self.kind[target[shown]] = kind[shown]

    def render(self) -> tuple[np.ndarray, np.ndarray]:
        self.image = np.zeros((self.width * self.height, 3), np.float32)
        self.kind = np.zeros(self.width * self.height, np.uint8)

        def lean(y):
            return LEAN * np.clip((GROUND - y) / LEAN_HEIGHT, 0, None) ** 1.5

        for stem in self.stems[:3]:
            self.stamp(stem, (0, 0), bend=lean)
        self.stamp(self.leaf, (0, 0), bend=lean)
        self.stamp(self.stems[3], (0, 0), bend=lean)
        self.poses = []
        for owner, ((base, _), petals, tilt) in enumerate(zip(FLOWERS, self.flowers, TILTS)):
            pose = rotation(math.radians(tilt))
            place = np.array([base[0] + lean(base[1]), base[1]])
            self.poses.append((pose, place))
            for layer, petal in enumerate(petals):
                if (owner, layer) == (STAMEN_FLOWER, STAMEN_LAYER):
                    self.stamp(self.stamens, place, pose)
                self.stamp(petal.sprite, place, pose @ petal.matrix)
        self._sparkle()
        return self.image.reshape(self.height, self.width, 3), self.kind.reshape(self.height, self.width)

    def _sparkle(self) -> None:
        for i in np.flatnonzero(self.sparkle_light > 0.03):
            pose, place = self.poses[self.sparkle_flower[i]]
            x, y = (pose @ self.sparkle_offset[i] + place) * self.k + self.shift
            light = float(self.sparkle_light[i])
            arm = self.sparkle_reach[i] * self.k * (0.45 + 0.55 * light)
            reach = math.ceil(1.5 * arm)
            left, right = max(0, int(x) - reach), min(self.width, int(x) + reach + 1)
            top, bottom = max(0, int(y) - reach), min(self.height, int(y) + reach + 1)
            if left >= right or top >= bottom:
                continue
            dx = np.abs(np.arange(left, right) + 0.5 - x)[None]
            dy = np.abs(np.arange(top, bottom) + 0.5 - y)[:, None]
            thin = max(0.6, SPARKLE_WIDTH * self.k)
            star = np.exp(-(dy / thin) ** 2 - (dx / (0.55 * arm)) ** 2) + np.exp(-(dx / thin) ** 2 - (dy / (0.55 * arm)) ** 2)
            star += 0.8 * np.exp(-(dx ** 2 + dy ** 2) / (2.2 * self.k) ** 2)
            star = (SPARKLE_LIGHT * light * star).ravel().astype(np.float32)
            target = (np.arange(top, bottom)[:, None] * self.width + np.arange(left, right)).ravel()
            self.image[target] += star[:, None] * self.sparkle_color[i]
            self.kind[target[star > 0.35]] = SPARK_M


def load_font(size: int, bold: bool = False) -> pygame.font.Font:
    return pygame.font.Font(pygame.font.match_font(FONT_NAMES, bold=bold), size)


class Painter:
    def __init__(self, width: int, height: int):
        self.size = (width, height)
        self.k = width / WIDTH
        self.canvas = pygame.Surface(self.size, 0, 32)
        size = max(5, round(CHAR_SIZE * self.k))
        font = load_font(size, BOLD)
        self.cell_w = font.size("0")[0]
        self.cell_h = max(1, round(size * LINE_HEIGHT))
        self.cols, self.rows = width // self.cell_w, height // self.cell_h
        self.grid_size = (self.cols * self.cell_w, self.rows * self.cell_h)
        self.hud_font = load_font(max(11, round(HUD_SIZE * self.k)))
        self.sample = (self.cols * CELL_SAMPLES[0], self.rows * CELL_SAMPLES[1])
        self.scene = Scene(self.sample[0], round(self.sample[0] * self.grid_size[1] / self.grid_size[0]))
        self._build_atlas(font)
        self._build_letters()
        self._build_bloom()

    def _build_atlas(self, font: pygame.font.Font) -> None:
        self.chars = sorted(set(" " + "".join(WORDS.values()) + EDGE_CHARS))
        self.blank = self.chars.index(" ")
        self.atlas = np.zeros((len(self.chars), self.cell_w, self.cell_h), np.uint32)
        shapes = np.zeros((len(self.chars), CELL_SAMPLES[0] * CELL_SAMPLES[1]), np.float32)
        for i, char in enumerate(self.chars):
            cell = pygame.Surface((self.cell_w, self.cell_h), 0, 32)
            glyph = font.render(char, True, (255, 255, 255))
            cell.blit(glyph, (0, (self.cell_h - glyph.get_height()) // 2))
            self.atlas[i] = pygame.surfarray.array3d(cell)[:, :, 0].astype(np.uint32) * 0x010101
            small = pygame.transform.smoothscale(cell, CELL_SAMPLES)
            shapes[i] = pygame.surfarray.array3d(small)[:, :, 0].T.ravel() / 255.0
        self.edge_codes = np.array([self.chars.index(char) for char in dict.fromkeys(EDGE_CHARS)])
        shapes = shapes[self.edge_codes]
        shapes = shapes - shapes.mean(axis=1, keepdims=True)
        self.edge_shapes = (shapes / np.maximum(np.linalg.norm(shapes, axis=1, keepdims=True), 1e-6)).T

    def _build_letters(self) -> None:
        row, col = np.mgrid[0:self.rows, 0:self.cols]
        self.letters = np.full((SPARK_M + 1, self.rows, self.cols), self.blank, np.int64)
        for kind, word in WORDS.items():
            codes = np.array([self.chars.index(char) for char in word])
            self.letters[kind] = codes[(col + 5 * row) % len(word)]

    def _build_bloom(self) -> None:
        self.shrink = max(1, round(BLOOM_SCALE * self.scene.width / WIDTH))
        self.small = tuple(math.ceil(side / self.shrink) for side in (self.scene.height, self.scene.width))
        self.lerp = []
        for full, small in zip((self.scene.height, self.scene.width), self.small):
            place = np.clip((np.arange(full) + 0.5) / self.shrink - 0.5, 0, small - 1)
            low = np.minimum(place.astype(np.int64), small - 2)
            self.lerp.append((low, (place - low).astype(np.float32)))

    def _bloom(self, image: np.ndarray) -> np.ndarray:
        rows, cols = self.small
        padded = np.zeros((rows * self.shrink, cols * self.shrink, 3), np.float32)
        padded[:image.shape[0], :image.shape[1]] = np.minimum(image, BLOOM_CEILING)
        small = padded.reshape(rows, self.shrink, cols, self.shrink, 3).mean(axis=(1, 3))
        peak = small.max(axis=2, keepdims=True)
        bright = small * np.clip((peak - BLOOM_THRESHOLD) / (1 - BLOOM_THRESHOLD), 0, 1)
        glow = sum(gain * soft_blur(bright, max(1, round(radius * self.scene.width / WIDTH * BLOOM_SCALE / self.shrink))) for radius, gain in zip(BLOOM_RADII, BLOOM_GAINS))
        glow = np.maximum(glow * np.array(BLOOM_TINT, np.float32) * GLOW_STRENGTH - 0.003, 0)
        (low, part), (left, share) = self.lerp
        glow = glow[low] * (1 - part)[:, None, None] + glow[low + 1] * part[:, None, None]
        return glow[:, left] * (1 - share)[None, :, None] + glow[:, left + 1] * share[None, :, None]

    def _cells(self, image: np.ndarray, kind: np.ndarray):
        across, down = CELL_SAMPLES
        if image.shape[:2] != self.sample[::-1]:
            surface = pygame.surfarray.make_surface((np.clip(image, 0, 1) * 255).astype(np.uint8).transpose(1, 0, 2))
            surface = pygame.transform.smoothscale(surface, self.sample)
            image = pygame.surfarray.array3d(surface).transpose(1, 0, 2).astype(np.float32) / 255.0
        blocks = image.reshape(self.rows, down, self.cols, across, 3).transpose(0, 2, 1, 3, 4)
        row = ((np.arange(self.sample[1]) + 0.5) * kind.shape[0] / self.sample[1]).astype(np.int64)
        col = ((np.arange(self.sample[0]) + 0.5) * kind.shape[1] / self.sample[0]).astype(np.int64)
        kind = kind[row[:, None], col].reshape(self.rows, down, self.cols, across).max(axis=(1, 3))
        return blocks.reshape(self.rows, self.cols, down * across, 3), kind

    def _characters(self, blocks: np.ndarray, kind: np.ndarray):
        color = blocks.mean(axis=2)
        char = np.take_along_axis(self.letters, kind[None].astype(np.int64), axis=0)[0]
        char[color.max(axis=2) < DARKEST_LETTER] = self.blank
        level = np.maximum(color @ LUMA, 1e-4)
        around = box_blur(box_blur(level, 1, 0), 1, 1)
        color = color * np.clip(1 + SHARPNESS * (1 - around / level), 0.65, 1.5)[..., None]
        front = self._expose(color)
        back = front * CELL_FILL
        light = blocks @ LUMA
        low, high = light.min(axis=2), light.max(axis=2)
        edge = np.flatnonzero(((high - low) > np.maximum(EDGE_CONTRAST, EDGE_SHARE * high)).ravel())
        block, light = blocks.reshape(-1, *blocks.shape[2:])[edge], light.reshape(-1, light.shape[2])[edge]
        low, high = low.ravel()[edge, None], high.ravel()[edge, None]
        share = (light - low) / (high - low)
        match = (share - share.mean(axis=1, keepdims=True)) @ self.edge_shapes
        star = kind.ravel()[edge] == SPARK_M
        char.reshape(-1)[edge] = np.where(star, char.ravel()[edge], self.edge_codes[np.argmax(match, axis=1)])
        bright = (block * (share ** 2)[..., None]).sum(axis=1) / (share ** 2).sum(axis=1, keepdims=True)
        dark = (block * ((1 - share) ** 2)[..., None]).sum(axis=1) / ((1 - share) ** 2).sum(axis=1, keepdims=True)
        front.reshape(-1, 3)[edge] = self._expose(bright * EDGE_LIGHT)
        back.reshape(-1, 3)[edge] = self._expose(dark + (block.mean(axis=1) - dark) * EDGE_FILL) * CELL_FILL
        return char, front, back

    @staticmethod
    def _expose(color: np.ndarray) -> np.ndarray:
        color = color * BRIGHTNESS
        peak = np.maximum(color.max(axis=-1, keepdims=True), 1e-6)
        shown = np.where(peak > 0.75, 1 - 0.25 * np.exp(-(np.maximum(peak, 0.75) - 0.75) / 0.25), peak)
        soft = np.where(color > 0.75, 1 - 0.25 * np.exp(-(np.maximum(color, 0.75) - 0.75) / 0.25), color)
        return 0.5 * (color * (shown / peak) + soft)

    def _layer(self, color: np.ndarray) -> pygame.Surface:
        pixels = (np.clip(color, 0, 1) * 255 + 0.5).astype(np.uint8).transpose(1, 0, 2)
        return pygame.transform.scale(pygame.surfarray.make_surface(pixels), self.grid_size).convert(self.canvas)

    def draw(self) -> pygame.Surface:
        image, kind = self.scene.render()
        glow = self._bloom(image)
        char, front, back = self._characters(*self._cells(image + GLOW_TINT * glow, kind))
        ink = self.atlas[char.T].transpose(0, 2, 1, 3).reshape(self.grid_size)
        mask = pygame.Surface(self.grid_size, 0, 32)
        pygame.surfarray.blit_array(mask, ink)
        letters = self._layer(front)
        letters.blit(mask, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        pygame.surfarray.blit_array(mask, 0xFFFFFF - ink)
        ground = self._layer(back)
        ground.blit(mask, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        letters.blit(ground, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        light = pygame.surfarray.make_surface((np.clip(glow, 0, 1) * 255 + 0.5).astype(np.uint8).transpose(1, 0, 2))
        self.canvas.fill(BACKGROUND)
        self.canvas.blit(pygame.transform.smoothscale(light, self.grid_size), (0, 0))
        self.canvas.blit(letters, (0, 0), special_flags=pygame.BLEND_RGB_MAX)
        self._draw_hud(int((char != self.blank).sum()))
        return self.canvas

    def _draw_hud(self, letters: int) -> None:
        font, margin = self.hud_font, round(HUD_MARGIN * self.k)
        line = round(font.get_linesize() * 1.25)
        lines = ((USERNAME, HUD_COLOR),
                 (f"bloom 100%   opal {OPAL_HUE:4.0%}", HUD_DIM),
                 (f"letters {letters:,}", HUD_DIM))
        top = self.size[1] - margin - line * len(lines)
        for i, (text, color) in enumerate(lines):
            self.canvas.blit(font.render(text, True, color), (margin, top + i * line))


def show(image: pygame.Surface) -> None:
    desk_w, desk_h = pygame.display.get_desktop_sizes()[0]
    fit = min(1.0, desk_w * 0.95 / image.get_width(), desk_h * 0.88 / image.get_height())
    size = (round(image.get_width() * fit), round(image.get_height() * fit))
    window = pygame.display.set_mode(size)
    window.blit(pygame.transform.smoothscale(image, size), (0, 0))
    pygame.display.flip()
    while True:
        event = pygame.event.wait()
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            return


def main() -> None:
    os.environ.setdefault("SDL_WINDOWS_DPI_AWARENESS", "permonitorv2")
    pygame.init()
    try:
        pygame.display.set_mode((1, 1), pygame.HIDDEN)
        print("Görsel çiziliyor...")
        image = Painter(WIDTH, HEIGHT).draw()
        path = Path(__file__).with_suffix(".png")
        pygame.image.save(image, str(path))
        print(f"Kaydedildi: {path}")
        pygame.display.set_caption(f"{path.name} - kapatmak için Esc")
        show(image)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
