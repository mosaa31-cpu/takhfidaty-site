/* تخفيضاتي — العروض الحية
   بيجيب العروض من Worker الرصد (من غير أسعار) ويرسمها في الصفحة.
   العرض اللي يخلص بيختفي من الـJSON، فبيختفي من الصفحة في أول تحديث. */
(function () {
  'use strict';


  /* الزائر بيقرا من الـAPI الحية (الـCDN بيخزنها ١٢٠ ثانية، والـAPI نفسه بيقرا من
     قاعدة البيانات مرة كل ٩٠ ثانية) — عشان العرض اللي خلص يختفي بسرعة.
     لو الـAPI فشلت، بنرجع لنسخة ثابتة بيكتبها البيلد، وبعدها نسخة المتصفح المحفوظة،
     وبعدها بلوك فاضي. */
  var API = 'https://takhfidaty-deals-api.mosaa31.workers.dev/deals.json';
  var SNAP = '/data/deals.json';
  var TAG = 'takhfidaty00-21';  // no valid Amazon.eg tag yet
  /*KNOWN:START*/
  var KNOWN = {};
  ('B0001P08WY,B0002DE70O,B0007CKI3A,B000AOZKB0,B000G28J00,B000G2AWDC,B0019UQDCE,B001AW07T6,B001B19TQS,B001CJ2N94,B0038E15JU,B0038E8OOO,B0039N480I,B003AUZKYI,B003U3YKAA,B005A417K8,B005A4195G,B005U86AAG,B007B8UOPK,B00AEFCUDQ,B00AU55L4K,B00CEX7SA6,B00G4UHN3C,B00GSUCEJ6,B00K5FKDKM,B00QUW96H0,B00T41Y1NS,B00VG9ZQ6M,B00YECZEL0,B00YJJB7YG,B00ZOOKDU4,B0114C1W40,B0114C2NRK,B0114C3GDA,B0114C7JQU,B0114DO9VC,B0114E67CA,B0114E6PQI,B0114EAKD2,B0114EBVVM,B013YBAA60,B014EUQOGK,B014RHUHWC,B016YH166E,B01DEW66WQ,B01DL94I3Q,B01GH5GSLG,B01GH5JPH0,B01J5KSPM0,B01JRY5FUE,B01KVAZPOO,B01KVB0OFI,B01KXFLJM4,B01KZKP8SI,B01LVXKFZ1,B01LZQA8WB,B01N322FR3,B06XS14HKW,B06ZZKCNY3,B071HTLKRF,B071S2NX3G,B071Z2Q68Y,B072BZ62QS,B0734HFS2G,B073VCT41J,B0742FVGND,B0742JBJMW,B075L6BL61,B0779JLQYH,B077N513Z1,B07815C5QP,B078HD3ZRG,B07931KZY2,B07953KM9C,B07BG1DMJL,B07BW8Z1FY,B07BXZSCRL,B07CB9CM1V,B07CZFND66,B07D2F8JPG,B07D76Q61L,B07DP1TF93,B07FCPL253,B07FZ5DSWC,B07FZPPXHQ,B07GQY3BJ6,B07GZKMMF4,B07HBBZVZG,B07JQ6QPVL,B07K5YQC7Y,B07L9JPGW6,B07LBJMF3S,B07LBS2S8J,B07M79Q9KJ,B07MMN4DH5,B07MQKXC4Q,B07MS4QX37,B07MTQ7BNT,B07MTW7CFW,B07MVSTKCV,B07MVY1KJF,B07MVY4CYY,B07MW1FL4H,B07MW1YWYL,B07MW3KD2F,B07NZJ34LN,B07P7YSG1G,B07PCP19B5,B07PJM141K,B07PLSDPYN,B07Q4XPFHC,B07Q6WLX5J,B07QXYC7MS,B07RGWCGLM,B07S23CY8K,B07S247GVH,B07S3755HX,B07S3VNC2P,B07S48Q7R5,B07SNSXNSX,B07VRSTQ7Z,B07W4DRQK7,B07WHNSGFG,B07Y28SBBM,B07Y8JTWT3,B07Z21P2X5,B07Z359X9L,B081544SQX,B081DP3QJ1,B081MWCGJ7,B082BQGTMS,B082F24V89,B082WTL6JG,B083FGTJWW,B083V41T6M,B083X1PHYV,B083X627ZB,B0842MBKBF,B084645KXH,B084LNGJZW,B08518TGJX,B0851PPGNG,B0851QDXHM,B0856WTFXH,B085D3D2Y4,B085DMP6MG,B0868R2ZTV,B0869BCJV1,B086DTP966,B086V1PZ5Q,B086Z2WR6Y,B0874W39DQ,B087DBL6V9,B087QG8QY8,B0881VJPM9,B0883C927S,B088F8TLX8,B089W4STPT,B08B8XG5MC,B08B8XGFGS,B08B8XL6JX,B08BCTPPVD,B08BJ17NM2,B08BLLNV44,B08C78XKM7,B08CB4H4V6,B08CS92DCB,B08CY3WZFN,B08FBBTNMD,B08HVZB6JH,B08HVZZ1NH,B08HW11ZG8,B08HX8YG11,B08K7LPBPG,B08KNTCB9X,B08KTBJFPD,B08KVW7D5N,B08L1QNDTC,B08M5VS691,B08MFKJTVG,B08MVQBRYK,B08MVV3Q4G,B08N15CQ23,B08N5WP9NP,B08N64F336,B08P51VFF5,B08P8GMMTG,B08PTZY3Z8,B08QFM5MQN,B08QW48JSB,B08QW55VC8,B08R9YL1M3,B08RJKM3XQ,B08SWNY2BZ,B08T1G3KZC,B08T713Y58,B08TY5VHYB,B08V11HCW8,B08V8FN1TP,B08VH1VX9Z,B08WJ2ZDG3,B08WJJ1YZF,B08WJJ81WS,B08WJJJMPN,B08WJJJMRN,B08WJJK4H1,B08WJJMDRR,B08WJJMWBP,B08WJLFBSC,B08WJLG7SQ,B08WJLGZ3S,B08WJM8JS7,B08WJM9PXG,B08WJMNCD6,B08WJN1SKB,B08WJNBM6G,B08WJNC2XR,B08WJNGTK8,B08WJNMWX5,B08WJPTXZB,B08WJPWRG9,B08WJPYF9M,B08WJQ2LM6,B08WJQ45WP,B08WJQ4QYL,B08WT39GCF,B08X64T5YG,B08X67T1VH,B08X68P7M5,B08XRRVVVX,B08XRX5B76,B08XXTRC1Q,B08Y8ZQGKY,B08YN93GWX,B08YXYX31H,B08YY2SR1K,B08YY2VPN7,B08Z49DXMD,B08Z8G1QY3,B08ZNRFQBM,B08ZT3235D,B08ZYCXGWN,B091CGGQHY,B091CHBGRX,B091CZ8LJ8,B091J4M7ZH,B091J59D5Y,B091J7X91T,B091KMZP1V,B091NZ7MLQ,B091NZ7NT6,B091NZSHBC,B091P6LJJN,B091V98CVD,B091V9YX2Z,B0922QXNN2,B0922YXK96,B0923188L9,B092H9JLW1,B092HBTSPD,B092LGB59J,B092LPQBMW,B09321K97R,B09321TRQ7,B0936HXGJ4,B093FT4SHL,B093TY15ZT,B093X1YZM7,B094HJ4JSH,B094J9KMD8,B0957K5FL7,B095CLQ1PT,B095NKLNCF,B0965LF719,B0968XVLPM,B096CPFRD5,B096FMVXH4,B096L48B11,B096L5T9JB,B096NC2WH8,B096W252JR,B097LLC31C,B097MMZ3GX,B097MP9Q68,B097VCDFDV,B098Q3KTX6,B098TT5RN6,B098TV13LD,B098TVSTYJ,B098TW19X3,B098TW4739,B098TX2PY5,B0995VV6R4,B099MYJVWX,B099RSP42X,B09BDD8Q74,B09BDF9FFG,B09BDFYJ2X,B09CNMLZS3,B09DF9NWC7,B09DG9YK7G,B09DGRJT9Z,B09DK1QV3T,B09GKBV77S,B09GPC6PSK,B09H6LZR7Y,B09HPTP8LT,B09JCKYRV2,B09JCLZB7J,B09JP6WH5V,B09JSQKGXK,B09JSXLKD4,B09JWY4WW6,B09KQP311K,B09KQQCRBV,B09KQQH6X2,B09KQQZ71T,B09KRH3ZCR,B09KVH2GNC,B09KXYC7QV,B09L1QCSZV,B09L5JTPQB,B09LZ3YM9P,B09LZ6MXNS,B09M6XFZSW,B09MC5VCFS,B09MC69ND2,B09MC6CX2W,B09MKDQKCN,B09MTGGJY7,B09N9NMDDY,B09NMQG6Z9,B09NSWPGNP,B09NTRFCR8,B09P79F3FC,B09PL9PJFF,B09QCJR992,B09QVCTXTB,B09SLXLK72,B09TBVH96M,B09TPNR7V8,B09TSM2JMC,B09VF4VBVF,B09VPDKRHQ,B09VQMN2QC,B09X4D56V7,B09XGJG6T1,B09XXLJKX5,B09Y2842HP,B09YKTXFY2,B09YL89WQT,B09YLCXLKY,B09YVHS9GW,B09YVP1D1H,B0B12KMLG6,B0B133Y7TK,B0B18LMX3W,B0B1B793GY,B0B1D3D6F3,B0B1L69CBP,B0B1T7QF9F,B0B2JT2S88,B0B2L8Z7KV,B0B2LBPGPW,B0B2WSMNYF,B0B348PSL7,B0B36MW521,B0B3DPRH8G,B0B3DQ2655,B0B3DRMH8T,B0B3F5G6RX,B0B3RVZ2SC,B0B468WHBF,B0B49ZY1RS,B0B4H578XZ,B0B4SD4BN8,B0B59SWP4F,B0B5ZQTHJN,B0B6FDW6CM,B0B6FV8RTB,B0B6RRP6Z8,B0B74J1KYK,B0B74JS567,B0B74JWMQ6,B0B7VZ87BC,B0B82TLXZX,B0B86LMYRH,B0B8841NND,B0B8NW4SWZ,B0B8NYF6MV,B0B8NYK1YG,B0B8YRD5V4,B0B8ZLXF9V,B0B94JXYVD,B0B97RF8ZZ,B0B9BMZ6TC,B0B9BNHPN9,B0B9C8MJ2B,B0B9LF7SL3,B0B9LPJMLP,B0B9LQ344D,B0B9LQ6Z3K,B0B9LRN5Z6,B0B9S7Q2WY,B0BB2Q9DQR,B0BBRM214V,B0BBRRHSVK,B0BBRTLD61,B0BBVWK5VS,B0BBW782XR,B0BC4SZVQ9,B0BCDYMQHP,B0BCQ6L1Y8,B0BCQYSW4Y,B0BD9J465K,B0BDXM4VP7,B0BFN7JN2Z,B0BG6451X4,B0BG64HD5K,B0BG67V243,B0BG68W46V,B0BGGMFTFY,B0BGR4JX3F,B0BGSWSVCS,B0BH4N8WPV,B0BHRHR1GR,B0BHRHXDKP,B0BHRKD9HG,B0BHST5KJP,B0BHXH2VLR,B0BJ49G8CN,B0BJKJMKP4,B0BJKQ5NJF,B0BJL347T8,B0BJL3C6H1,B0BJQH2VHG,B0BKFYTSVV,B0BKZ2V1TJ,B0BL3PRB3F,B0BLCK8171,B0BLNMJ76D,B0BM7HJ1Z9,B0BMPY8HKL,B0BMYLRTDZ,B0BN8FC6V1,B0BN8GZ6WC,B0BN8JBMJ8,B0BNHG4R8G,B0BNNFQWDP,B0BNW9XMV2,B0BNWCHVP6,B0BNWF39KZ,B0BPDYD69X,B0BPF11X9Z,B0BPS4RNWW,B0BPTDTPDT,B0BQL8QW7D,B0BQLG6NJN,B0BQRL7F8N,B0BR2NDSV4,B0BR4BN54P,B0BRN45MWB,B0BRNS4K74,B0BRQX5PFH,B0BRY7RW1X,B0BS1K37D1,B0BS45MR4N,B0BSNTRPCN,B0BT5VHKX1,B0BT8JMKNF,B0BT9TR8WX,B0BTK1T8FK,B0BTK59Q22,B0BTKBRSL8,B0BTTQ2J5T,B0BTTQWB2T,B0BTX3LMBT,B0BV6LPJ2M,B0BV7KR7WY,B0BVMRCDRH,B0BVMTPBF7,B0BVMVX5B4,B0BVQ3R1S8,B0BVQ6HCQY,B0BVRLBS9J,B0BVZYZYX5,B0BW6NJYF8,B0BW942P8W,B0BWNVG29J,B0BX93FMNM,B0BX969QTN,B0BX97Q5GB,B0BX98PXK2,B0BXB2CNQ3,B0BXJPP5HF,B0BXLQQKNR,B0BXPMRTM5,B0BXYB528W,B0BYL3764X,B0BYT7W8GX,B0BZ7DF8LT,B0BZX9S2BP,B0BZXBDSP2,B0BZXGSLZ8,B0C1963K88,B0C29B621C,B0C2MT5BDP,B0C2VNQRX8,B0C34XQ59V,B0C35C7W8X,B0C3786HVM,B0C39BQ4TW,B0C39BXDHT,B0C3JR94PM,B0C3MDZC5Q,B0C3WF7KJY,B0C3WG2K5X,B0C3WG37BW,B0C3WLQMZF,B0C3WXQY4S,B0C4PFX3HJ,B0C4PV2S8K,B0C53L23W1,B0C53WPLF6,B0C547P5LJ,B0C599WBS7,B0C5CMNMK3,B0C5GMFVXJ,B0C5TV1SK2,B0C5VVNBLV,B0C5W6V8BX,B0C5XFFHSD,B0C62HHPKF,B0C62HNBZK,B0C62HTPMF,B0C69W3ZWC,B0C6FKFHVB,B0C6QZNL42,B0C6VL26BY,B0C6VTKXG1,B0C6VZF53Y,B0C77XNGS5,B0C7C4YLGD,B0C7C88JFD,B0C7H31HMB,B0C7WJVQN6,B0C83S83WG,B0C8J4L4JV,B0C97RW5N1,B0C998TF9N,B0C99WNTRM,B0C9DT2117,B0C9QT4145,B0C9QXPHNQ,B0C9QYY56V,B0C9SSXQTG,B0C9ST3247,B0C9XT6D3X,B0C9ZS6ZVQ,B0CB1SZW1T,B0CBBP8BQX,B0CBRW6R3C,B0CCSJFDJY,B0CCVCF454,B0CD1Y9FMQ,B0CD7YXKBR,B0CD7Z66FC,B0CD81L7KQ,B0CDQ9MZLR,B0CDQ9RW15,B0CDQ9WFZT,B0CDQBP577,B0CDQC8R3P,B0CDQCCD6K,B0CDQCFLCW,B0CDQCWJ9L,B0CDQDDLDS,B0CDTWQJG3,B0CF1Z9JLM,B0CF9LX7TP,B0CFJZK6PT,B0CFKJFYVR,B0CFPHTMDX,B0CFPL6CFY,B0CFR1GRSF,B0CFRHXDD3,B0CFW2G9WL,B0CFYMGC9W,B0CGDD1DZ8,B0CGJKBSH9,B0CGK8QBCC,B0CGLDSDPC,B0CGMPW7CP,B0CGNDYN2M,B0CGPWGCLJ,B0CGPXMLKX,B0CH3P2DBD,B0CH55PCJ6,B0CH5F9F7J,B0CH5G6Y3H,B0CH5GF552,B0CH5GVZ5X,B0CHGK4GLQ,B0CHGK61FP,B0CHH9NJ7N,B0CHHPMWM3,B0CHXLNJPD,B0CJ3B1S2T,B0CJ3G3H8Q,B0CJ8SRJV5,B0CJF94M8J,B0CJJYY61L,B0CJQ1Q1CN,B0CJQ96KKM,B0CJV3F4NY,B0CK64CHJY,B0CKF3WZCP,B0CKLYDVDJ,B0CKR2L2ZC,B0CKS2C3D4,B0CKS2KRZY,B0CKTS4YB1,B0CKXXRR4P,B0CKXXT67Z,B0CKXXXP5T,B0CKXY4FMR,B0CKXZTP7W,B0CKY149BL,B0CKY1BW3W,B0CKY1K77Q,B0CL384JZL,B0CL5M64CR,B0CL7FYL58,B0CL7GPTTB,B0CL8FHWVL,B0CLKPNDS4,B0CLP51H1Z,B0CLPKWSHQ,B0CLQ1G2H4,B0CLQBC1B1,B0CLSS91BK,B0CM1VMZGH,B0CM6MSVD3,B0CMD3HZ2Q,B0CMH53VBX,B0CMQV7WMD,B0CN5MRZFC,B0CN72V8QV,B0CN77BJD5,B0CN9M2HLW,B0CNH6ZSN4,B0CNLSD7Q4,B0CNT5T94S,B0CNZH5GNR,B0CP2F3VHW,B0CP7NV936,B0CPC8TF59,B0CPCHLDCK,B0CPDKT3YL,B0CPDN1Y9N,B0CQ26VKH6,B0CQ2VH7NP,B0CQ2X9XLW,B0CQ52LB8H,B0CQ551F44,B0CQ5KM2XC,B0CQHPMPD8,B0CQHZBV3T,B0CQJW789K,B0CQLJRKVJ,B0CQLKKSJX,B0CQM75JTP,B0CQR66178,B0CQVST8JP,B0CQZD4JL4,B0CQZD4LWQ,B0CR4J6V9H,B0CR57SMSG,B0CR7G2S32,B0CSDTXDD1,B0CSHJD29R,B0CSPFJN1P,B0CSSFS52L,B0CSX89CM1,B0CSZ1THD8,B0CTKFNLL9,B0CTKGY2BR,B0CTKH25TG,B0CTMJN35S,B0CTTQMNPX,B0CTVLX8GR,B0CTXR9658,B0CTZNM8WZ,B0CTZR9J4P,B0CV113RXB,B0CV13K2M1,B0CV13QPST,B0CV3JQVYK,B0CV8Z9DSM,B0CVFKR3P4,B0CVFMC2QS,B0CVHDM74S,B0CVN3R44W,B0CVQ8JKGT,B0CVQLKFDV,B0CVZF15HN,B0CVZFM385,B0CVZZ5WTB,B0CW994NW5,B0CW9JMNGV,B0CWL62ZX3,B0CWRZ7TFJ,B0CX556421,B0CX8MT2M2,B0CX8Y3CMG,B0CXDXP8VR,B0CXJBLJPB,B0CXQ37R7D,B0CXSPYWC4,B0CXSRSZ39,B0CYCBPR6L,B0CYNBR4LJ,B0CYNDQQH9,B0CYQ5JQF4,B0CYQ6NHHQ,B0CYQ7PP9C,B0CYQ877X1,B0CYT7R4RF,B0CYT9YPLV,B0CYTBDDXK,B0CYTBGT78,B0CYTC6BQS,B0CYTCT6GB,B0CYTDL822,B0CYTG5VFL,B0CYTGQ343,B0CYVGXHQH,B0CYVN6JM8,B0CYY66K1H,B0CZ1W6SMP,B0CZDLSV69,B0CZJCGNL1,B0CZLLL6ZD,B0CZLMYJXW,B0CZLMYN8M,B0CZPNZJQ3,B0CZPP4WRT,B0CZPQZJFY,B0CZRYGTQS,B0CZS3K762,B0CZS5QBDM,B0CZS65SM4,B0D15GDCMY,B0D15QRTBG,B0D1CKSDBB,B0D1CNVNB7,B0D1FQPHYF,B0D1G2FRFH,B0D1SBJDFZ,B0D22RLPP3,B0D268VQM3,B0D2H2BQBJ,B0D2XNVJFD,B0D2ZBVZSX,B0D31YZ6N3,B0D33LL289,B0D3HZ3NBD,B0D3P8ZP21,B0D3XXZPXQ,B0D3XY5VL3,B0D3XYMXJ1,B0D3XYVR49,B0D3XYVVS4,B0D3Z39D1R,B0D41W56Q2,B0D429542W,B0D42DBK41,B0D462JMRF,B0D46ZCY4J,B0D46ZSTZ6,B0D47KWL93,B0D48X2268,B0D49Z6KLC,B0D4B1S9G3,B0D4H581WL,B0D53N7BXJ,B0D54FP8L1,B0D54HPL8J,B0D54LN31L,B0D54PSQ4G,B0D5BP8F9P,B0D5CC8Z1R,B0D5CZSM5N,B0D5D2YDZT,B0D5D984J4,B0D5D9CHDR,B0D5J342J1,B0D5KNHN8Y,B0D5WV92WT,B0D5WY3Y45,B0D5Y6WW1D,B0D5YBWM5B,B0D5YQWYKT,B0D5YSQ94C,B0D5YTGQ5J,B0D68S2G1P,B0D6BPY3SC,B0D6C6RDYM,B0D6C8RJCF,B0D6KYMKCX,B0D6RY1XGN,B0D6W9H19Y,B0D79Z85XM,B0D7TDWZVN,B0D81DDNX7,B0D82HSRJ1,B0D83ZT6YT,B0D854LDQM,B0D8Q6CH4W,B0D8Q7SFJM,B0D8QFGKMV,B0D914LQBH,B0D915NG86,B0D91ZWJP8,B0D9NPDLG3,B0D9TJGG2Y,B0D9YT6B5G,B0D9YZQVQT,B0DB1753RZ,B0DBGBGBCD,B0DBGBK4BZ,B0DBGBTPCG,B0DBGC5Y81,B0DBGCHLHG,B0DBGCJMJM,B0DBGCSSP7,B0DBGDR6SB,B0DBHRWRKC,B0DBLYMRMP,B0DC5DRK5B,B0DC5DYDHL,B0DC5F7P3N,B0DC5FB9BF,B0DC5FDHDK,B0DCFZ1YMX,B0DCLTYHNB,B0DCSSCF75,B0DCZL629R,B0DD245XHJ,B0DD2G76ZW,B0DD2LKJ64,B0DD2LNP6R,B0DD2Z3N4H,B0DD476XDW,B0DD52TXBJ,B0DD5787X2,B0DD87JP11,B0DDKWS9K3,B0DDYF6W4R,B0DF6GZD8F,B0DF6L5PKT,B0DF7ZMPY9,B0DFFR685G,B0DFVJ17VF,B0DFYHR6TW,B0DFYJKVXC,B0DFYJTVWY,B0DFYZN9V3,B0DFZPR9Z4,B0DG2KX5FB,B0DG2MB7DR,B0DG2WQMRD,B0DG5BJNRK,B0DG5MQR3G,B0DG61N9FC,B0DG61RGX9,B0DG6G915N,B0DG6QWPRN,B0DG6XST4H,B0DG6ZLPTV,B0DGCKMZX6,B0DGF8PX4Z,B0DGGKSV1X,B0DGL7HGNB,B0DH4VM2XK,B0DH8LFHP7,B0DHGFL1L8,B0DHGGS1JZ,B0DHGJKZWH,B0DHGLZ7ZX,B0DHGTBC2T,B0DHH9P123,B0DHHN7M8S,B0DHPDJ19Q,B0DHSMJKVX,B0DHSNK11L,B0DHTYK36W,B0DHX9RGF5,B0DHXF5SH4,B0DHXFVZ6D,B0DHXG2H2Q,B0DHYNWXCW,B0DHZRR3X8,B0DHZSY6LZ,B0DHZT3BWM,B0DHZT783P,B0DHZT94P4,B0DHZTK7BX,B0DHZTQQTG,B0DHZV3YTH,B0DHZVQP9W,B0DJ7C1GSW,B0DJ8XCBZ8,B0DJ8YZZ1C,B0DJ96RTZB,B0DJ9K7ZKL,B0DJC2P7L8,B0DJDFF3GJ,B0DJDFP3GY,B0DJDGW2GV,B0DJDJT7ST,B0DJGMFD3J,B0DJGMPM5Q,B0DJHHTQ25,B0DJKXK47L,B0DJMBHY48,B0DJRWY3DL,B0DJSRFDPH,B0DK2BJ271,B0DK31X3DH,B0DK3SG7XZ,B0DK4YL443,B0DK4YMHTB,B0DK527PD5,B0DK52DWQ8,B0DK5D81VV,B0DK6P3TZG,B0DK71CTCK,B0DK9QNZ35,B0DKFBC4FX,B0DKPFJWPV,B0DKXN5X1W,B0DL399R92,B0DL4NQCLR,B0DL6W4Y4F,B0DL7F53X8,B0DL7MT14Q,B0DL7P31DM,B0DLBFLZH7,B0DLBNJ1W4,B0DLPTZ646,B0DLVBM7NG,B0DM2N5GP1,B0DM3PTZ9C,B0DM7BTDS5,B0DM9F26QH,B0DMGND8GR,B0DMPD9Y9H,B0DMPY4F2R,B0DMV3BMGP,B0DMVGVW7C,B0DMVHZBT9,B0DMVJ8BZY,B0DMVJB2V3,B0DN26GV6P,B0DN26M81Y,B0DN2XFSZL,B0DN63JFH5,B0DN9GD564,B0DNB4JMPV,B0DNM7RZVY,B0DNMWHNM6,B0DNQWRFQS,B0DNX1V7SH,B0DNX2MRHF,B0DP16B6QX,B0DP1J2L5Z,B0DP6FC35D,B0DPB3YQ8H,B0DPJ4GCFM,B0DPMFL6PM,B0DPXMJYY2,B0DQ181HVY,B0DQ5N493R,B0DQ8N99DT,B0DQ8TF318,B0DQ8TZLBY,B0DQ8XF7CC,B0DQ8Z16JW,B0DQ932YVM,B0DQ94WR83,B0DQB1YC8R,B0DQJFJQJS,B0DQLB8BCM,B0DQLNK6ZX,B0DRLKMRL8,B0DRTF8XQY,B0DRV2BXFG,B0DRZ8QJYV,B0DS29H3SS,B0DS2CGVTY,B0DS47GQR9,B0DSG46XDL,B0DSG78QRH,B0DSGH84DV,B0DSJMFRTN,B0DSLB5CST,B0DSLR86N6,B0DSLZLTKK,B0DSM2ZD48,B0DSQZZWB4,B0DSR7LPQD,B0DSW3RDRQ,B0DT2H5RC8,B0DT4DR3MC,B0DTFCMQJH,B0DTFD67C4,B0DTG9PCTT,B0DTHHVBQ6,B0DTHJ64WG,B0DTQ2JRBX,B0DTQ3JBDC,B0DTQ85XDK,B0DV1TH4B6,B0DV5KH21H,B0DVCJSHQT,B0DVCKWPNZ,B0DVQ3Y475,B0DVT36SD8,B0DVT4DVFM,B0DVT846Q5,B0DVTB4R18,B0DVXF7SKF,B0DVZ53T4Z,B0DVZMWYMM,B0DW996VGV,B0DWLVD4HN,B0DX18PPZM,B0DX7CZ24X,B0DX7DY4W6,B0DX7F6RVQ,B0DX7FQHK5,B0DX7GHDHX,B0DXC3D7YV,B0DXN3S17R,B0DXN3YYC1,B0DY31TBNW,B0DZ12HXWM,B0DZ26KQ7J,B0DZV2Z559,B0DZVRLQ8K,B0DZXMRVWS,B0F194DNX7,B0F1KWSQ3G,B0F1L6Z4JZ,B0F1TYC29X,B0F1TZ6F9N,B0F1WSSCXR,B0F1WWKMTK,B0F1WWKYVJ,B0F1WWR7PB,B0F1WZH2KT,B0F1WZQKFK,B0F1X2VTGV,B0F1X3YC9N,B0F1X42758,B0F1X4B3NK,B0F1X65JD7,B0F1X7WQZZ,B0F1X92Y4J,B0F1XBLJMS,B0F1XBPSZG,B0F1XD7J34,B0F1XDC4S6,B0F1XDK3X9,B0F1XGDHQ6,B0F1XK5WZQ,B0F1XLJT5Z,B0F1XNF4S4,B0F1XS5Y7C,B0F1XWX4NB,B0F1XXGYS4,B0F1XXGZCL,B0F1YZVL5R,B0F226P27S,B0F2B21XRK,B0F2B2PTRM,B0F2B3MYT5,B0F2B3QT2R,B0F2B3R69Q,B0F2B3V6GX,B0F2B4CKCB,B0F2B4CMJG,B0F2B4X7NV,B0F2B5PWVD,B0F2B5ZJXG,B0F2B6HDF8,B0F2B6HRH2,B0F2B7N2NM,B0F2B7SXLB,B0F2B8W3RN,B0F2B93TYV,B0F2BBDH4H,B0F2BC6K8Q,B0F2BSQV4B,B0F2F93VY1,B0F2F99G89,B0F2FJY1Z9,B0F2FQCH5S,B0F2FR8CQ2,B0F2FSX24T,B0F2FSXQ9T,B0F2FWR6XQ,B0F2FWVS6D,B0F2FYJLS7,B0F2G3Z8R4,B0F2G44G93,B0F2G7PMGN,B0F2G7XKFN,B0F2G9VZSD,B0F2G9X63T,B0F2GCGP2W,B0F2GDJXS5,B0F2GQVQK7,B0F332WRF5,B0F33596FQ,B0F3377HMT,B0F3384LCL,B0F33XTLNN,B0F348ZVB3,B0F3D9WZQB,B0F3DBT3YD,B0F3DC8VCB,B0F3RZZZF9,B0F3W24R1P,B0F3XMB9XF,B0F4CQYQVN,B0F4CRB7XZ,B0F4D1PLY7,B0F4D3Z447,B0F4DBRRFQ,B0F4DLQWR2,B0F4DP5FSY,B0F4DW2DQP,B0F4XHBTJ1,B0F5HX4RDP,B0F5M8F4N3,B0F5VDGK7H,B0F5Y991H6,B0F613C4RF,B0F63Y5YLV,B0F642N2WL,B0F66QNK5B,B0F6LTDN2Z,B0F6VLJJBK,B0F7FCD86M,B0F7FMFP8D,B0F7GF5S6D,B0F7LXC5RF,B0F7QJFPK8,B0F7SJ9MT8,B0F7XV8DL2,B0F7XWVPGS,B0F8437568,B0F844QS1C,B0F8462GXX,B0F846L9NJ,B0F8841GGF,B0F88F62TC,B0F89L37HK,B0F8VQFXMR,B0F8W48LJR,B0F92LYDKK,B0F9469827,B0F947M6ZQ,B0F948M3LF,B0F98WB7MY,B0F99LDLWW,B0F9B33DH1,B0F9FNZL8C,B0F9FR6BTK,B0F9LDBVF5,B0F9QVBD86,B0F9VLF8MF,B0F9WJ7S5D,B0F9X5KCK9,B0F9ZYQR3K,B0FBKPWHYV,B0FCJPTB2C,B0FCPZ45YX,B0FCYLFDDM,B0FD8SDPKZ,B0FD9Q8C7R,B0FDKPQBSV,B0FF2RS83W,B0FFLBLCYL,B0FFN8RKKG,B0FFQNWWH7,B0FGDD1XNX,B0FGDL2BXC,B0FGTZ1S31,B0FGVNLFG7,B0FGVRK9DG,B0FGVTTT5D,B0FGVVJVYP,B0FGVVLW9G,B0FGVVMFRG,B0FGVVND9N,B0FGVW8PVP,B0FGWN6P5V,B0FH3843SL,B0FH386GVY,B0FHJ1DGVG,B0FHJMT1FB,B0FHJNL7J3,B0FHKPPJNP,B0FHKQNF6F,B0FHQ5SYCV,B0FHQ5VQ5F,B0FHQPN7XY,B0FJ2YTHHQ,B0FJ5Q4VMM,B0FJMC76CL,B0FJMDJ9C1,B0FJMGPW1T,B0FJMHH1VF,B0FJMJDPCB,B0FJMJFVXB,B0FK3P4VVQ,B0FK6CKRN7,B0FK6V2C5H,B0FK7BLB59,B0FK7HMYYH,B0FK7NMCVM,B0FKBLDJVR,B0FKH5K2D9,B0FKHGKKD2,B0FKHH7NK3,B0FKHKBR31,B0FKHPTJ8P,B0FKNL3TF9,B0FKVW3PC1,B0FLJP5KTZ,B0FLMF75FV,B0FLWVKXZS,B0FLWWQGZW,B0FM8CRZHN,B0FMLWXFDQ,B0FMQ4M8G8,B0FMR7H8FT,B0FMS75V31,B0FN7WNLCC,B0FN7YLSFK,B0FND1XJCN,B0FNNHB5DB,B0FNNKLLVJ,B0FNNL87SN,B0FNNN64DX,B0FNNN68F1,B0FNNNG6X9,B0FNP21ZMW,B0FNP43G3M,B0FNPDC626,B0FNPDM5BL,B0FNWM943P,B0FNX6SSYY,B0FNX7H46H,B0FP1QM57M,B0FP1V7LD8,B0FP2FNW8V,B0FPD4NFYK,B0FPGP3MGT,B0FPJRVW58,B0FPQ1W9N6,B0FPQPTMDG,B0FPQQGND1,B0FPQQR4R6,B0FPXDF4QJ,B0FPXVZ9N2,B0FQ326TJC,B0FQ43S9H9,B0FQBZCGCF,B0FQBZG498,B0FQBZVKL2,B0FQC1WY73,B0FQC1YRLQ,B0FR1FSCLZ,B0FR2PWCFT,B0FR2YQCKG,B0FR67HWRD,B0FRCR9L1N,B0FRMT4TCP,B0FRN1D6DN,B0FRNLG1XR,B0FRSGC73Z,B0FRSN8MK5,B0FRXPRSR1,B0FRXW8PDH,B0FSLPV731,B0FSS4MDXG,B0FSSFZY63,B0FSSN87KZ,B0FSST19F7,B0FSSXDM4J,B0FSSYSYT8,B0FSSZ3KJW,B0FST2WR1H,B0FST513WQ,B0FSTF1B6C,B0FT2WT32G,B0FT2WT8XY,B0FT2WV8SL,B0FT2WVCD6,B0FT338L4G,B0FT33DBVY,B0FT33FT5V,B0FT351DQR,B0FT35G59N,B0FT35VWCR,B0FT367RMQ,B0FT37RZKY,B0FT3821F1,B0FT39GD7X,B0FT3P7Q64,B0FT3P9LM2,B0FT3PB739,B0FT3VFV3T,B0FT3VNQ7Y,B0FT3W9LGL,B0FT3WM49P,B0FT3WSQQZ,B0FT3XDLVC,B0FT3Y6GS3,B0FT3Y8JFS,B0FT3YJYDF,B0FT3YND4P,B0FT3YT78Q,B0FT3YW8NM,B0FT3YWHJN,B0FT3Z1FJS,B0FT3Z21J4,B0FT3Z5H3Y,B0FT3Z7X5Q,B0FT3Z89MS,B0FT3ZBJSZ,B0FT3ZDDBX,B0FT3ZGL4F,B0FT3ZTZ1V,B0FT3ZX3Z4,B0FT415H3Z,B0FT41QJYF,B0FT421BPP,B0FT421DLW,B0FT423S3F,B0FT42CKMP,B0FT42MGQG,B0FT4353PY,B0FT43T8JC,B0FT43TTK4,B0FT43Y8HN,B0FT447MRR,B0FT44JVL9,B0FT4544PR,B0FT472PRC,B0FTSFJPPF,B0FTSFKK3T,B0FTSKVB24,B0FTXTCJ9Z,B0FTXV7JKS,B0FTXVR1R5,B0FV3C1ZB1,B0FV3FNBBM,B0FV3HXTK5,B0FV74T9R8,B0FVC9KRKD,B0FVC9M8SP,B0FVCCMJPG,B0FVCS1WBH,B0FVCSJJ87,B0FVD954Z9,B0FVDV8FGM,B0FVF1BYMP,B0FVF1TF21,B0FVF4TYJZ,B0FVFSTCZQ,B0FVFWM1RX,B0FVSJWSWR,B0FVSL3RQ8,B0FVTC1W67,B0FVX8GB5G,B0FVX9TQRX,B0FVXCP1LS,B0FVXFLC9P,B0FVXFXDL6,B0FVXG5DC9,B0FVXGLPST,B0FVXGMDTM,B0FVXGNCPB,B0FVXGZ89Q,B0FVXGZS5T,B0FVXH1LN8,B0FVXHRN2W,B0FVXJZ6JV,B0FW224X65,B0FW251N9W,B0FW25YF5R,B0FW263HTX,B0FW2M4BYK,B0FW2RGQDR,B0FW2Y2G28,B0FW2YT7HM,B0FW2ZSCCJ,B0FW334C6J,B0FW3K29ND,B0FW3K34VH,B0FW3KQJQL,B0FW3RJTH8,B0FW3VQ5DJ,B0FW3ZVLW7,B0FW41VRD5,B0FW533FFJ,B0FW53L4X1,B0FW53SCHJ,B0FW54MVZ8,B0FW55L3BR,B0FW5KJVSX,B0FW6LD3D9,B0FW74LJWW,B0FW74T5HR,B0FW7758F4,B0FW7DGPM1,B0FW7H94MF,B0FW7HLZLW,B0FW7Q5S36,B0FW7VDHLM,B0FW7VML4T,B0FW87LLW9,B0FW8YBTKP,B0FW9KB7YL,B0FW9TT4G1,B0FWD6Q3LX,B0FWD7859V,B0FWD7BH45,B0FWD7K4HK,B0FWD7X37G,B0FWD88KJJ,B0FWD8D266,B0FWD98CXZ,B0FWD9MRBM,B0FWKMFHLB,B0FWTZYKRP,B0FWVCJM2S,B0FWVM37PX,B0FWX8GPBW,B0FWZX4K9X,B0FX17Z9K8,B0FX418XT8,B0FX5MXCLR,B0FXBDKGPK,B0FXH3K7CX,B0FXH7H1QW,B0FXMK7KM1,B0FY39FJ8N,B0FY6MH1F2,B0FYC8J6C9,B0FYGYCFWF,B0FYJM768S,B0FYJMF64L,B0FYJQRSDS,B0FZCST8HQ,B0FZDBDS69,B0FZLS8Y8D,B0FZVQV4KZ,B0G1CK31QN,B0G1NF87KD,B0G1PCD1SM,B0G1PMT49R,B0G2HRQYWN,B0G2JJMG83,B0G2JXY7P5,B0G2KFJDBY,B0G2MTJQSY,B0G2Y5FV21,B0G2Y5RCNY,B0G366KQJF,B0G44ZS1FQ,B0G453CMJ8,B0G4MJ2YGM,B0G4NNZJHK,B0G4SMGD8C,B0G4WJVHKB,B0G4WVNFN4,B0G4WXWT8R,B0G4WZ7TJL,B0G4XV84Q4,B0G53L24DF,B0G598J6PN,B0G59KML3G,B0G657S8RN,B0G662XB71,B0G6DRYG1Q,B0G6DSS288,B0G6FCL2Z4,B0G6FJQVHB,B0G6FLDM5T,B0G6FNYM1Z,B0G6FWD8N7,B0G6FYL1NC,B0G6G11DPH,B0G6KNC9ZZ,B0G6M57GPR,B0G6SYNZD8,B0G6TSZPZG,B0G6TZH25H,B0G7J7JXKV,B0GBYR5BKR,B0GCDHJ2Q8,B0GCG6Z16H,B0GCG82ZPF,B0GCGHBGBL,B0GCP1SXR8,B0GD2127LL,B0GD8YY8L9,B0GDGXC8NN,B0GFPW78CQ,B0GFXJLSZ8,B0GGHTLNCQ,B0GGHZTW1V,B0GGJ1X44Q,B0GGJ3GL12,B0GH1JPLMT,B0GH6V92XT,B0GHJY27NV,B0GHKYD9QQ,B0GHL74LCN,B0GHRV41HB,B0GHWPDHPY,B0GHYGSZZL,B0GHZDQ9K8,B0GJQ9SCXH,B0GK2B7YWC,B0GKCXJ337,B0GKYMFYFL,B0GL8C2VDH,B0GL8Z7XPG,B0GL95DJNB,B0GL98D3XN,B0GLKM13T4,B0GLR739TW,B0GM2CWC6R,B0GMCLT976,B0GMTGR9L3,B0GMWTHDW7,B0GMXVFYBX,B0GN5RTNCR,B0GNKFS7FR,B0GNKPRLYJ,B0GNMC296K,B0GNMKX7R1,B0GNSJBNQM,B0GNSKV4G5,B0GNVR4Q51,B0GP979QXV,B0GPSC8K71,B0GQ5CYRN7,B0GQBTLKJ3,B0GQBVT5PT,B0GQLVXZVT,B0GQLYXDGH,B0GQNTCJ5R,B0GQZ5N6TH,B0GR15DKCL,B0GR1TM5DH,B0GR62HYVK,B0GR6YXXNC,B0GR77X3RN,B0GR7CQQX6,B0GRMHF3MR,B0GRPMWT6D,B0GRSLKXD3,B0GS6QLHGJ,B0GS9P33BN,B0GS9R4R22,B0GSB5HFGL,B0GSGT5VGY,B0GSKMYT4V,B0GSP2M5RX,B0GSRM9LQN,B0GSRZNRSG,B0GSS5VJQV,B0GT64X4RV,B0GTG3ZJTS,B0GVNK7TFP,B0GVY8JP9H,B0GW41FV1R,B0GW5W2LTT,B0GWCGR4JH,B0GWF5BYQP,B0GWF5TJNS,B0GWFCYV9P,B0GWFF6CJM,B0GWFTKT4B,B0GWJ2XFGG,B0GWK4KGPY,B0GWK5HWQB,B0GWLJHTT7,B0GWMBM4DV,B0GX7455NK,B0GX79PD62,B0GX7L9NJD,B0GXBS4VZS,B0GXBTW6C2,B0GXBYV3W6,B0GXBYXNQK,B0GXFJDMKK,B0GXPZ2SN8,B0GXS939PG,B0GXXR5L93,B0GYJSH7J8,B0GYLJ1MWT,B0GYM4SM3F,B0GYM5186C,B0GYPHYL3T,B0GZCPNCRS,B0GZCWKQMZ,B0GZRSFVZM,B0GZXBY82W,B0H16F32DS,B0H18K1L92,B0H1CVG5N6,B0H1D2S3WY,B0H1P3ZW95,B0H1RM1JR7,B0H1T5NYT2,B0H22BZMQ1,B0H2717QDB,B0H2BF6HKJ,B0H2BH1XW8,B0H2BJPZ3P,B0H2BJXGDF,B0H2BKJ897,B0H2BM4WR1,B0H2BMQ62K,B0H2BVQ27G,B0H2FPP2VQ,B0H2HTV3KY,B0H2HW7GK2,B0H2HXZL4Z,B0H2HYCY2V,B0H2HYVPTY,B0H2J4SVV5,B0H2JGRTX4,B0H2JSQ9NB,B0H2JWC43T,B0H2MF1D6N,B0H2PZQJY9,B0H2QP48B4,B0H2SFKTY4,B0H2SKW4XF,B0H2SNCKKK,B0H2VHCW7Q,B0H2VXZ634,B0H2W4YCJZ,B0H322J3CW,B0H3LBWGHP,B0H3MBX13L,B0H3ST43Z8,B0H3T4LRY5,B0H3T4RVSZ,B0H3T6PWSW,B0H3T75BCR,B0H3TJVHRW,B0H41LXBGQ,B0H41MF586,B0H41ZWXQW,B0H49GK9TV,B0H4D1GJRZ,B0H4DLJPLS,B0H4H861CB,B0H4P1GH5W,B0H4RJ8GBC,B0H4RQLG1Y,B0H4VPCTKS,B0H4WJ3F7B,B0H58PP4BN,B0H59BJ8VL,B0H5F3LZ76,B0H5KJPR3S,B0H5KNTFZS,B0H5KPXGZN,B0H5THKBKQ,B0H5TZWFR3,B0H5XGZ1RY,B0H68LZFYD,B0H6C8F9ZV,B0H6MSJ49Z,B0H6MVM91B,B0H6MW4GDZ,B0H6MXMYNJ,B0H6RCT8Q9,B0H6VKX5Q9,B0H6WPFMTN,B0H6WVVCC1,B0H717MNGM,B0H75R4PJ8,B0H7N8511J,B0H7QD8YCQ,B0H7XN9874,B0H82QFQGL,B0H83GNPC6,B0H83PBFKK,B0H83R9NYN,B0H876QLMP,B0H8QN839T,B0H8SM29M8,B0H8TCWZYF,B0H8YQC3S9,B0H8YSVWWV,B0H8Z3JJ9P,B0H956WGCM,B0H9NSW5SP,B0H9P8CR3J,B0H9YZ5H3H,B0H9Z5CXQV,B0H9Z6J84Y,B0HB47SRZX,B0HB497L64,B0HB5RGPRG,B0HB65DN74,B0HBNZDPM3,B0HBQDTRGS,B0HBQT2DXQ,B0HBX8YCQ2,B0HBXJC2JC,B0HBXLCNP2,B0HCH4HNT5,B0HCHFT322,B0HD9PM2ZQ,B0HDM2VS1Z,B0HDPR3CW7,B0HDZTNB6B,B0HDZYXTJC,B0HF6KYM3C,B0HFB38CVT,B0HFBMJQH7,B0HFDL7TQQ,B0HFFJZXV2,B0HFFLC62Q,B0HFG39F9Y,B0HFG6KBL8,B0HFGHKGYL,B0HFK2TJWY,B0HFNQ21MT,B0HFYQKZP9,B0HG446LM7,B0HGBDCK6M,B0HGGH9MBL,B0HGM8RN2N,B0HGRSKGP1,B0HH6TL3XQ,B0HH9GHZK8,B0HHDYSVYV,B0HHFHYKL7,B0HHY59ZW9,B0HJ3W73YQ,B0HJ8RBGYZ,B0HJ92VHNT,B0HJMVVNHR,B0HJN9GC11,B0HJNPKMJB,B0HJSLNR5L,B0HJY6WBF8,B0HJY7LSQT,B0HJZZ3CMW,B0HK1CZ716,B0HK1FLZDL,B0HK28ZCH9,B0HKDHHGHN,B0HKHVPHQW,B0HKJRH7FT,B0HKSZV41L,B0HKTBCPCP,B0HKYV6JSY,B0HKZ15HCN,B0HKZ6GC9G,B0HKZJ1RYQ,B0HL6KSSJ4,B0HL9NZ599,B0HLMLJKKZ,B0HLMLZVSP,B0HLN92J58,B0HLN93FGZ,B0HLR38PMF,B0HLS5C8CL,B0HLS6JFVW,B0HLWV4SLZ,B0HLXKNXF1,B0HLXMF6ZT,B0HLXVLN6F,B0HLXWZGP3,B0HLXXYXFM,B0HLY1RR9Y,B0HLZG4DDH,B0HLZHSG67,B0HLZTG6LK,B0HM1QLV3D,B0HM1XWT9V,B0HM73C37Y,B0HM96P4RL,B0HMG2F97L,B0HMR6GV9T,B0HMXCW1Y9,B0HN2SQXT8,B0HN84KQX4,B0HN84WDT2,B0HNGZ31BS,B0HNH5XBZD,B0HP3LKJ6P,B0HP3N479H,B0HP6LX3BV,B0HP76BFLW,B0HPBX9D7H,B0HPCMK7SG,B0HPLXLHF6,B0HPMBNL2S,B0HPQMHXW3,B0HPYCJ5K7,B0HPYMHJB3,B0HPZZ8MLB,B0HQ12T1LM,B0HQ13J7XL,B0HQ18V3WZ,B0HQ1B1GW6,B0HQ1F7L33,B0HQ1K6XKS,B0HQ1KYFHJ,B0HQ5CNM53,B0HQ5HC6MG,B0HQ5LG4K7,B0HQ5LH428,B0HQ5M6G4D,B0HQ5MBTB5,B0HQBN7MDQ,B0HQCKDZNR,B0HQDFF5GR,B0HQDFLBJW,B0HQDJZZ56,B0HQDQ9RN6,B0HQDRY7J9,B0HQDTKW4V,B0HQJ86LRC,B0HQJCMY3H,B0HQJSBXPV,B0HQVF15MC,B0HQWRCBHG,B0HQX17NBY,B0HQXDYKYM,B0HR5KQMVT,B0HR67VVQP,B0HR6KXRHL,B0HRG2K1FT,B0HRRMWWJG,B0HRRRRZ6Z,B0HRSMGR8P,B0HRSTD458,B0HRZXZZV3,B0HS32JVHC,B0HS7K2S9X,B0HSKYVQRN,B0HSSJVCCX,B0HSWRNFZR,B0HT17G4CZ,B0HV2YRJFQ,B0HV5MQM51,B0HV895KZP,B0HV953ZS4,B0HWL4DTCQ,B0HWMBPDV3,B0HWTPHZWF,B0HWTVN5HL,B0HWYYKM6T,B0HXMRQY89').split(',').forEach(function (a) { KNOWN[a] = 1; });
  /*KNOWN:END*/
  /* The deals API stores titles with HTML entities already escaped (e.g. &#x27;),
     so a card title rendered as text showed the entity literally. Decode once. */
  function decodeEnt(s) {
    return String(s == null ? '' : s)
      .replace(/&#x([0-9a-fA-F]+);/g, function (_, h) { return String.fromCharCode(parseInt(h, 16)); })
      .replace(/&#(\d+);/g, function (_, d) { return String.fromCharCode(parseInt(d, 10)); })
      .replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&apos;/g, "'")
      .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
  }
  /* أسماء عربية للعروض اللي عنوانها لاتيني. الخريطة بتتولد في البيلد
     (data/title_ar.json -> site/assets/title_ar.json)، فكل اسم بيترجم مرة واحدة بس.
     لو الخريطة مش موجودة أو الطلب فشل، بنعرض العنوان زي ما هو. */
  var AR_URL = '/assets/title_ar.json';
  var TK_AR = {};
  /* عزل النص اللاتيني جوه الاسم العربي، وإلا المتصفح بيعيد ترتيب الكلمات */
  var LATIN_RUN = /[A-Za-z0-9][A-Za-z0-9&+.\/'\u2019-]*(?:[ ][A-Za-z0-9][A-Za-z0-9&+.\/'\u2019-]*)*/g;
  function bidi(s) {
    return String(s == null ? '' : s).replace(LATIN_RUN, function (m) { return '\u2066' + m + '\u2069'; });
  }
  function titleOf(t) {
    var raw = String(t == null ? '' : t);
    var dec = decodeEnt(raw);
    return bidi(TK_AR[raw] || TK_AR[dec] || dec);
  }
  function loadAr() {
    try {
      return fetch(AR_URL).then(function (r) {
        return r.ok ? r.json() : {};
      }).then(function (m) {
        if (m && typeof m === 'object') TK_AR = m;
      }).catch(function () {});
    } catch (e) { return Promise.resolve(); }
  }


  var AMZ = 'https://www.amazon.eg/dp/';
  var PAGE = 48;
  var REFRESH_MS = 60000;




  var CAT_LABEL = {
    fashion: 'أزياء',
    beauty: 'تجميل',
    office: 'مكتبية',
    arts: 'فنون وحرف',
    health: 'صحة وعناية',
    pets: 'حيوانات أليفة',
    tools: 'أدوات',
    garden: 'حديقة',
    toys: 'ألعاب',
    sports: 'رياضة',
    home: 'المنزل',
    electronics: 'إلكترونيات',
    kids: 'أطفال',
    care: 'عناية',
    grocery: 'بقالة',
    other: 'أقسام تانية'
  };
  var CAT_ORDER = ['fashion', 'electronics', 'home', 'beauty', 'sports', 'kids', 'grocery', 'office', 'arts', 'health', 'pets', 'tools', 'garden', 'toys', 'care', 'other'];


  var GUIDE = {
    electronics: '/articles/charger-guide',
    home: '/articles/warranty-guide',
    sports: '/articles/warranty-guide',
    kids: '/articles/fake-reviews',
    care: '/articles/online-returns',
    grocery: '/articles/grocery-online',
    other: '/articles/real-discount'
  };


  var grid = document.getElementById('live-grid');
  if (!grid) return;
  var statusEl = document.getElementById('live-status');
  var moreBtn = document.getElementById('live-more');
  var filterWrap = document.getElementById('live-filters');
  var searchEl = document.getElementById('live-q');
  var statCount = document.getElementById('stat-count');
  var statCats = document.getElementById('stat-cats');
  var statUpdated = document.getElementById('stat-updated');


  var all = [];
  var view = [];
  var shown = 0;
  var cat = 'all';
  var q = '';
  var signature = '';


  // /deals?cat=fashion -> open with that filter already on
  try {
    var preset = new URLSearchParams(location.search).get('cat');
    if (preset && CAT_LABEL[preset]) cat = preset;
  } catch (e) {}


  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }


  function ar(n) {
    return String(n).replace(/\d/g, function (d) { return '٠١٢٣٤٥٦٧٨٩'[+d]; });
  }


  function ago(sec) {
    if (!sec) return '—';
    var m = Math.round((Math.floor(Date.now() / 1000) - sec) / 60);
    if (m < 1) return 'دلوقتي';
    if (m < 60) return 'من ' + ar(m) + ' دقيقة';
    var h = Math.round(m / 60);
    if (h < 24) return 'من ' + ar(h) + ' ساعة';
    return 'من ' + ar(Math.round(h / 24)) + ' يوم';
  }


  function clock(sec) {
    try {
      return new Date(sec * 1000).toLocaleTimeString('ar-EG', { hour: '2-digit', minute: '2-digit' });
    } catch (e) {
      return '';
    }
  }


  function isVerifiedFresh(asin, maxAgeSec) {
    var card = document.querySelector('#live-grid .deal[data-asin="' + String(asin || '').toUpperCase() + '"]');
    if (!card) return false;
    if (card.getAttribute('data-verified') !== 'fresh') return false;
    var age = Number(card.getAttribute('data-verified-age'));
    return Number.isFinite(age) ? age <= (maxAgeSec || 900) : true;
  }
  window.TK_isVerified = isVerifiedFresh;


  function annotate() {
    var cards = document.querySelectorAll('#live-grid .deal[data-asin]');
    for (var i = 0; i < cards.length; i++) {
      var a = cards[i].getAttribute('data-asin');
      var v = VERIFIED[String(a || '').toUpperCase()];
      if (!v) { cards[i].setAttribute('data-verified', 'unverified'); continue; }
      cards[i].setAttribute('data-verified', v.age <= FRESH_SEC ? 'fresh' : 'stale');
      cards[i].setAttribute('data-verified-age', String(v.age));
      if (v.source) cards[i].setAttribute('data-price-source', v.source);
    }
  }


  function card(d) {
    var art = el('article', 'deal');
    art.setAttribute('data-asin', d.asin);
    var media = el('div', 'deal-media');
    var img = document.createElement('img');
    if (/^https:\/\/m\.media-amazon\.com\//i.test(d.img)) img.crossOrigin = 'anonymous';
    img.src = d.img;
    img.alt = titleOf(d.title);
    img.loading = 'lazy';
    img.decoding = 'async';
    img.width = 300;
    img.height = 300;
    img.addEventListener('error', function () { img.classList.add('is-loaded'); media.style.display = 'none'; });
    img.addEventListener('load', function () { img.classList.add('is-loaded'); });
    if (img.complete) img.classList.add('is-loaded');
    setTimeout(function () { img.classList.add('is-loaded'); }, 2500);
    media.appendChild(img);
    art.appendChild(media);


    var body = el('div', 'deal-body');
    body.appendChild(el('span', 'chip', CAT_LABEL[d.cat] || CAT_LABEL.other));
    body.appendChild(el('h2', 'deal-title live-title', titleOf(d.title)));
    body.appendChild(el('p', 'live-note', 'السعر والحالة على أمازون، وبيتغيروا في أي وقت.'));


    var a = document.createElement('a');
    a.className = 'btn btn-deal';
    if (KNOWN[d.asin]) {
      a.href = '/p/' + d.asin;
    } else {
      a.href = '/go/' + d.asin;   // counted by the go worker, which adds the tag
      a.target = '_blank';
      a.rel = 'nofollow sponsored noopener';
    }
    a.textContent = 'شوف السعر على أمازون';
    body.appendChild(a);


    var sh = el('button', 'btn btn-share', 'شارك');
    sh.type = 'button';
    sh.setAttribute('aria-label', 'شارك العرض');
    sh.addEventListener('click', function () {
      var u = location.origin + '/p/' + d.asin;
      if (window.tkShare) window.tkShare(u, d.title);
    });
    body.appendChild(sh);


    var guide = GUIDE[d.cat] || GUIDE.other;
    if (guide) {
      var g = document.createElement('a');
      g.className = 'deal-guide';
      g.href = guide;
      g.textContent = 'اقرأ قبل ما تشتري';
      body.appendChild(g);
    }


    art.appendChild(body);
    return art;
  }


  var page = 1;
  var pagerEls = ['live-pager-top', 'live-pager'].map(function (id) { return document.getElementById(id); }).filter(Boolean);
  var clearBtn = document.getElementById('live-q-clear');
  var luckyEl = document.getElementById('live-lucky');
  if (luckyEl) luckyEl.addEventListener('click', lucky);


  var amzCard = document.getElementById('amz-search');
  var amzLink = document.getElementById('amz-search-link');
  var amzNote = document.getElementById('amz-search-note');


  // Arabic search normalisation: أ/إ/آ -> ا, ة -> ه, ى -> ي, and drop tashkeel,
  // tatweel and zero-width marks, so «مكنسه» finds «مكنسة» and «اديداس» finds «أديداس».
  var AR_MAP = { '\u0623': '\u0627', '\u0625': '\u0627', '\u0622': '\u0627', '\u0629': '\u0647', '\u0649': '\u064a', '\u0624': '\u0648', '\u0626': '\u064a' };
  function norm(s) {
    return String(s == null ? '' : s)
      .toLowerCase()
      .replace(/[\u064b-\u0652\u0670\u0640\u200c\u200d\u200e\u200f]/g, '')
      .replace(/[\u0623\u0625\u0622\u0629\u0649\u0624\u0626]/g, function (c) { return AR_MAP[c] || c; })
      .replace(/\s+/g, ' ')
      .trim();
  }


  function haystack(d) {
    return norm(titleOf(d.title) + ' ' + (d.title || '') + ' ' + (CAT_LABEL[d.cat] || '') + ' ' + (d.asin || ''));
  }


  function totalPages() {
    return Math.max(1, Math.ceil(view.length / PAGE));
  }


  function readUrl() {
    try {
      var p = new URLSearchParams(location.search);
      var c = p.get('cat');
      if (c && CAT_LABEL[c]) cat = c;
      var qq = p.get('q');
      if (qq) { q = qq; if (searchEl) searchEl.value = qq; }
      var pg = parseInt(p.get('page'), 10);
      page = (pg > 0) ? pg : 1;
    } catch (e) { page = 1; }
    syncClear();
  }


  function writeUrl(push) {
    try {
      var qs = [];
      if (cat && cat !== 'all') qs.push('cat=' + encodeURIComponent(cat));
      if (q.trim()) qs.push('q=' + encodeURIComponent(q.trim()));
      if (page > 1) qs.push('page=' + page);
      var url = location.pathname + (qs.length ? '?' + qs.join('&') : '');
      if (push) history.pushState({ page: page, cat: cat, q: q }, '', url);
      else history.replaceState({ page: page, cat: cat, q: q }, '', url);
    } catch (e) {}
  }


  function syncClear() {
    if (clearBtn) clearBtn.hidden = !q.trim();
  }


  function apply(resetPage) {
    if (resetPage) page = 1;
    var needle = norm(q.trim());
    view = all.filter(function (d) {
      if (cat !== 'all' && d.cat !== cat) return false;
      if (needle && haystack(d).indexOf(needle) === -1) return false;
      return true;
    });
    renderPage();
    writeUrl(false);
    syncClear();
  }




  // Amazon search card: always under the local results, tag comes from the same TAG source.
  function updateAmazonCard() {
    if (!amzCard || !amzLink) return;
    var needle = q.trim();
    var url = 'https://www.amazon.eg/';
    if (needle) url = 'https://www.amazon.eg/s?k=' + encodeURIComponent(needle);
    if (TAG) url += (url.indexOf('?') >= 0 ? '&' : '?') + 'tag=' + encodeURIComponent(TAG);
    amzLink.setAttribute('href', url);
    amzLink.textContent = needle ? 'ابحث عن «' + needle + '» على أمازون' : 'ابحث على أمازون';
    var noLocal = needle && view.length === 0;
    if (amzNote) {
      if (noLocal) {
        amzNote.textContent = 'مفيش نتائج محلية لـ«' + needle + '». جرّب تدوّر عليها على أمازون.';
        amzNote.hidden = false;
      } else {
        amzNote.textContent = '';
        amzNote.hidden = true;
      }
    }
    if (noLocal) {
      amzCard.classList.add('is-empty');
    } else {
      amzCard.classList.remove('is-empty');
    }
  }




  // Feed loading with a hard timeout, one retry, and a last-good copy from
  // localStorage so a slow or failing API never leaves the page empty.
  function loadFeed() {
    var KEY = 'tk_feed_v1';
    function cached() {
      try {
        var raw = localStorage.getItem(KEY);
        if (!raw) return null;
        var o = JSON.parse(raw);
        if (!o || !o.t || !o.data) return null;
        if (Date.now() - o.t > 24 * 3600 * 1000) return null;
        return o.data;
      } catch (e) { return null; }
    }
    function keep(data) {
      try { localStorage.setItem(KEY, JSON.stringify({ t: Date.now(), data: data })); } catch (e) {}
    }
    function attempt(ms, url) {
      return new Promise(function (resolve, reject) {
        var done = false, ctl = null;
        try { ctl = new AbortController(); } catch (e) {}
        var timer = setTimeout(function () {
          if (done) return;
          done = true;
          try { if (ctl) ctl.abort(); } catch (e) {}
          reject(new Error('timeout'));
        }, ms);
        var opts = { cache: 'default' };
        if (ctl) opts.signal = ctl.signal;
        fetch(url || API, opts).then(function (r) {
          if (!r.ok) throw new Error('HTTP ' + r.status);
          return r.json();
        }).then(function (d) {
          if (done) return;
          done = true; clearTimeout(timer); resolve(d);
        }, function (e) {
          if (done) return;
          done = true; clearTimeout(timer); reject(e);
        });
      });
    }
    return attempt(6000, API).catch(function () {
      return attempt(5000, SNAP);
    }).then(function (d) {
      keep(d);
      return d;
    }).catch(function (err) {
      var c = cached();
      if (c) {
        try { console.warn('feed: live API and snapshot both failed, serving the cached copy'); } catch (e) {}
        return c;
      }
      throw err;
    });
  }


  function renderPage() {
    var tp = totalPages();
    if (page > tp) page = tp;
    if (page < 1) page = 1;
    var start = (page - 1) * PAGE;
    var end = Math.min(start + PAGE, view.length);
    grid.classList.remove('is-loading');
    grid.removeAttribute('aria-busy');
    grid.textContent = '';
    for (var i = start; i < end; i++) grid.appendChild(card(view[i]));
    annotate();
    moreBtn.hidden = true;
    updateStatus(start, end);
    updateAmazonCard();
    buildPager(tp);
    try { document.dispatchEvent(new Event('tk:refresh')); } catch (e) {}
  }


  function pageBtn(label, target, cls) {
    var b = el('button', cls, label);
    b.type = 'button';
    b.addEventListener('click', function () { goPage(target); });
    return b;
  }


  function calm() {
    try { return window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; }
  }


  function goPage(n) {
    page = n;
    renderPage();
    writeUrl(true);
    var top = grid.getBoundingClientRect().top + window.scrollY - 90;
    if (calm()) { window.scrollTo(0, top); return; }
    try { window.scrollTo({ top: top, behavior: 'smooth' }); } catch (e) { window.scrollTo(0, top); }
  }


  function lucky() {
    // «فاجئني» بيفتح صفحة المنتج على موقعنا بس: الكارت اللي مالهوش صفحة بيتستبعد
    var pool = ((view && view.length) ? view : all).filter(function (d) { return KNOWN[d.asin]; });
    if (!pool.length) return;
    var d = pool[Math.floor(Math.random() * pool.length)];
    location.href = '/p/' + d.asin;
  }


  function buildPager(tp) {
    pagerEls.forEach(function (p) { p.textContent = ''; p.hidden = tp <= 1; });
    if (tp <= 1) return;


    var nums = [];
    if (tp <= 7) {
      for (var i = 1; i <= tp; i++) nums.push(i);
    } else {
      nums.push(1);
      var from = Math.max(2, page - 1), to = Math.min(tp - 1, page + 1);
      if (from > 2) nums.push('\u2026');
      for (var j = from; j <= to; j++) nums.push(j);
      if (to < tp - 1) nums.push('\u2026');
      nums.push(tp);
    }


    pagerEls.forEach(function (p) {
      var prev = pageBtn('السابق', page - 1, 'pager-btn pager-prev');
      prev.disabled = page <= 1;
      prev.setAttribute('aria-label', 'الصفحة السابقة');
      p.appendChild(prev);


      nums.forEach(function (n) {
        if (n === '\u2026') { p.appendChild(el('span', 'pager-gap', '\u2026')); return; }
        var b = pageBtn(ar(n), n, 'pager-btn pager-num' + (n === page ? ' is-active' : ''));
        b.setAttribute('aria-label', 'صفحة ' + ar(n) + ' من ' + ar(tp));
        if (n === page) b.setAttribute('aria-current', 'page');
        p.appendChild(b);
      });


      var next = pageBtn('التالي', page + 1, 'pager-btn pager-next');
      next.disabled = page >= tp;
      next.setAttribute('aria-label', 'الصفحة التالية');
      p.appendChild(next);


      var info = el('span', 'pager-info', 'صفحة ' + ar(page) + ' من ' + ar(tp));
      p.appendChild(info);
    });
  }


  function actBtn(label, cls, onClick) {
    var b = el('button', cls, label);
    b.type = 'button';
    b.addEventListener('click', onClick);
    b.style.marginInlineStart = '8px';
    return b;
  }


  function syncFilters() {
    Array.prototype.forEach.call(filterWrap.querySelectorAll('.filter'), function (b) {
      b.setAttribute('aria-pressed', String((b.getAttribute('data-filter') || 'all') === cat));
    });
  }


  function resetAll() {
    cat = 'all';
    q = '';
    if (searchEl) searchEl.value = '';
    syncFilters();
    apply(true);
  }


  function updateStatus(start, end) {
    // 2026-12-30 (main): the 60-second refresh calls this with no arguments, and the line read
    // "بيتم عرض NaN–undefined من 745 عرض". The range is derived from the page state here, so
    // every caller prints a real range and the last page clamps to the real end.
    if (start == null || end == null || !isFinite(start) || !isFinite(end)) {
      var tp = totalPages();
      if (page > tp) page = tp;
      if (page < 1) page = 1;
      start = (page - 1) * PAGE;
      end = Math.min(start + PAGE, view.length);
    }
    statusEl.textContent = '';
    statusEl.hidden = false;
    if (view.length === 0) {
      if (q.trim()) {
        statusEl.textContent = 'مفيش نتائج لـ«' + q.trim() + '».';
      } else if (all.length) {
        statusEl.textContent = 'مفيش عروض في القسم ده دلوقتي.';
      } else {
        statusEl.textContent = 'مفيش عروض شغالة دلوقتي — الصفحة بتتحدّث لوحدها أول ما يرصد البوت عروض جديدة.';
      }
      if (all.length) {
        if (q.trim()) statusEl.appendChild(actBtn('امسح البحث', 'btn btn-ghost btn-sm', function () {
          q = ''; if (searchEl) searchEl.value = ''; apply(true);
        }));
        statusEl.appendChild(actBtn('شوف كل العروض', 'btn btn-primary btn-sm', resetAll));
      }
      return;
    }
    // 2026-12-30 (main): on /page/N the grid still shows the newest PAGE deals (the paged
    // list below it is what changes), so a range like "1-48" there is a lie about that page.
    // The line says what is actually on screen instead.
    if (/^\/page\/\d+/.test(location.pathname)) {
      statusEl.textContent = 'بيتم عرض أحدث ' + ar(end) + ' من ' + ar(view.length) + ' عرض';
      return;
    }
    statusEl.textContent = 'بيتم عرض ' + ar(start + 1) + '–' + ar(end) + ' من ' + ar(view.length) + ' عرض';
  }


  function buildFilters() {
    var counts = {};
    all.forEach(function (d) { counts[d.cat] = (counts[d.cat] || 0) + 1; });
    var cats = CAT_ORDER.filter(function (c) { return counts[c]; });
    if (cat !== 'all' && !counts[cat]) cat = 'all';  // preset for a category that has nothing right now
    filterWrap.textContent = '';
    var b = el('button', 'filter', 'كل الأقسام (' + ar(all.length) + ')');
    b.type = 'button';
    b.setAttribute('data-filter', 'all');
    b.setAttribute('aria-pressed', String(cat === 'all'));
    filterWrap.appendChild(b);
    cats.forEach(function (c) {
      var btn = el('button', 'filter', (CAT_LABEL[c] || c) + ' (' + ar(counts[c]) + ')');
      btn.type = 'button';
      btn.setAttribute('data-filter', c);
      btn.setAttribute('aria-pressed', String(cat === c));
      filterWrap.appendChild(btn);
    });
    statCats.textContent = ar(cats.length);
  }


  function load(first) {
    // لو الصفحة فيها كروت مبعوتة من السيرفر، سطر الحالة بتاعها أدق من «بنحمّل»
    if (first && !document.querySelectorAll('article.deal').length) statusEl.textContent = 'بنحمّل العروض…';
    loadFeed()
      .then(function (data) {
        var deals = (data && data.deals) || [];
        var seen = {};
        deals = deals.filter(function (d) {
          if (!d || !d.asin || seen[d.asin]) return false;
          seen[d.asin] = 1;
          // no brand-only titles, no uncategorised products, no missing images
          if (!d.title || d.title.trim().split(/\s+/).length < 3) return false;
          if (!d.cat || d.cat === 'other') return false;
          if (!d.img) return false;
          return true;
        });
        // newest detected first, then most recently seen, then a stable tiebreak
        deals.sort(function (a, b) {
          var f = (b.first || 0) - (a.first || 0);
          if (f) return f;
          var sn = (b.seen || 0) - (a.seen || 0);
          if (sn) return sn;
          return String(a.asin) < String(b.asin) ? -1 : 1;
        });
        var sig = data.generated_at + ':' + deals.length + ':' + (deals[0] ? deals[0].asin : '');
        all = deals;
        statCount.textContent = ar(deals.length);
        // الرقم لازم يبقى واحد في كل مكان: لو عدد العروض اتغيّر، نعيد الرسم عشان سطر الحالة يتزامن مع الكارت
        if (view.length !== deals.length) signature = '';
        statUpdated.textContent = clock(data.generated_at) || 'الآن';
        if (sig !== signature || first) {
          signature = sig;
          buildFilters();
          apply(false);
        } else {
          updateStatus();
        }
      })
      .catch(function () {
        // نداء واحد كمان قبل ما نعلن الفشل: أغلب الفشل بيبقى شبكة لسه صاحية
        if (first && !load.retried) {
          load.retried = true;
          setTimeout(function () { load(false); }, 1500);
          return;
        }
        // الصفحة فيها كروت مبعوتة من السيرفر: منقولش للزائر «مش قادرين» وفيه عروض قدامه
        var rendered = document.querySelectorAll('article.deal').length;
        if (first && !rendered) {
          statusEl.textContent = 'مش قادرين نجيب العروض دلوقتي. ';
          var ch = el('a', 'btn btn-primary btn-sm', 'القناة على تليجرام');
          ch.href = 'https://t.me/takhfidaty_eg';
          ch.target = '_blank';
          ch.rel = 'noopener';
          ch.style.marginInlineStart = '8px';
          var arch = el('a', 'btn btn-ghost btn-sm', 'أرشيف العروض');
          arch.href = '/archive';
          arch.style.marginInlineStart = '8px';
          statusEl.appendChild(ch);
          statusEl.appendChild(arch);
        }
      });
  }


  filterWrap.addEventListener('click', function (e) {
    var t = e.target.closest ? e.target.closest('.filter') : null;
    if (!t) return;
    cat = t.getAttribute('data-filter') || 'all';
    syncFilters();
    apply(true);
  });


  var timer = null;
  searchEl.addEventListener('input', function () {
    q = searchEl.value;
    syncClear();
    clearTimeout(timer);
    timer = setTimeout(function () { apply(true); }, 180);
  });


  searchEl.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { q = ''; searchEl.value = ''; apply(true); }
  });


  if (clearBtn) clearBtn.addEventListener('click', function () {
    q = '';
    searchEl.value = '';
    searchEl.focus();
    apply(true);
  });


  window.addEventListener('popstate', function () {
    readUrl();
    syncFilters();
    apply(false);
  });


  document.addEventListener('visibilitychange', function () {
    if (!document.hidden) load(false);
  });


  readUrl();
  loadAr().then(function () { load(true); });
  setInterval(function () { if (!document.hidden) load(false); }, REFRESH_MS);
})();
