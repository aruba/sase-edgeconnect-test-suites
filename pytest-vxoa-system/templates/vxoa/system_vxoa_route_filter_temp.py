from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import lab_credentials
import re
import time


class SystemVxoaRouteFilterTemp(object):
    """
    Steps of this template:
    1.Config BGP/OSPF on VRs(config special static subnet if have any)
    2.Config BGP/OSPF on SPs
    3.Verify BGP/OSPF Status
    4.Config Tunnels between SPs and verify tunnels Up

    5.Config Static Routes on SPs
    6.Config Route Filter
    7.Wait time for routes information exchange/update
    8.Verify Route Redistribution

    9.Modify Route Filter
    10.Verify Expected Behavior

    author: jhuang
    """

    # Overload the 'init' method to initialize variables
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        # Variables
        self.ecva_wan0 = self.tb_params['ecva-wan0-ip']
        self.ecva_lan0 = self.tb_params['ecva-lan0-ip']
        self.ecva_wan1 = self.tb_params['ecva-wan1-ip']
        self.ecva_lan1 = self.tb_params['ecva-lan1-ip']

        self.ecvc_wan0 = self.tb_params['ecvc-wan0-ip']
        self.ecvc_lan0 = self.tb_params['ecvc-lan0-ip']
        self.ecvc_wan1 = self.tb_params['ecvc-wan1-ip']

        self.vr1_g2 = self.tb_params['VR1-G2']
        self.vr2_g2 = self.tb_params['VR2-G2']
        self.vr3_g1 = self.tb_params['VR3-G1']
        self.vr4_g1 = self.tb_params['VR4-G1']

        self.vr7_g2 = self.tb_params['VR7-G2']
        self.vr8_g2 = self.tb_params['VR8-G2']
        self.vr9_g1 = self.tb_params['VR9-G1']

        # SPs
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.sps = []
        # VRs
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3', 'sqabgp3-VR4', 'sqabgp3-VR8', 'sqabgp3-VR9']
        # TGs
        self.tg_names = []
        # Tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['a2c_wan0', self.ecva_wan0, self.ecvc_wan0, 0],
            ['c2a_wan0', self.ecvc_wan0, self.ecva_wan0, 1]
        ]
        self.tunnels_count = [1, 1]
        # BGP-Phase: BGP-Phase1=0, BGP-Phase2=1, BGP-Phase3=2, BGP-Phase4=3
        self.bgp_phase = 3
        self.nbr_states = ['Idle', 'Connect', 'Active', 'OpenSent', 'OpenConfirm', 'Established']
        self.nbr_pwd = lab_credentials.get('lab_password')
        # Route-Map
        self.rtmap_bgp_in = {
            '0': {
                'bgp_102_in': {
                    "map_type": "bgp-inbound",
                    "prio": {
                        "10": {
                            "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                            "match": {"src_proto": "bgp"},
                            "set": {"action": "permit"}
                        }
                    }
                },
                'bgp_103_in': {
                    "map_type": "bgp-inbound",
                    "prio": {
                        "10": {
                            "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                            "match": {"src_proto": "bgp"},
                            "set": {"action": "permit"}
                        }
                    }
                }
            },
            '1': {
                'bgp_308_in': {
                "map_type": "bgp-inbound",
                "prio": {
                    "10": {
                        "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                        "match": {"src_proto": "bgp"},
                        "set": {"action": "permit"}
                    }
                }
            }
            }
        }
        self.rtmap_bgp_out = {
            '0': {
                'bgp_102_out': {
                    "map_type": "bgp-outbound",
                    "prio": {
                        "10": {
                            "self": 10,
                            "comment": "bgp_out_10",
                            "enabled": True,
                            "gms_marked": False,
                            "match": {
                                # "prefix": "<redacted-ip>/24",
                                "src_proto": "local"
                            },
                            "set": {
                                # "bgp_lcl_pref": "123",
                                # "bgp_med": "45",
                                # "bgp_community": "678:90",
                                # "nhop_addr": "<redacted-ip>",
                                # "bgp_asn_prepend_cnt": "1",
                                "action": "permit"
                            }
                        },
                        "20": {
                            "self": 20,
                            "comment": "bgp_out_20",
                            "enabled": True,
                            "gms_marked": False,
                            "match": {
                                # "prefix": "<redacted-ip>/24|<redacted-ip>/24",
                                # "comm_flt": "123:45|678:90",
                                "src_proto": "bgp"
                            },
                            "set": {
                                # "bgp_lcl_pref": "12",
                                # "bgp_med": "3",
                                # "bgp_community": "4:5",
                                # "nhop_addr": "<redacted-ip>",
                                # "bgp_asn_prepend_cnt": "6",
                                "action": "permit"
                            }
                        },
                        "30": {
                            "self": 30,
                            "comment": "bgp_out_30",
                            "enabled": True,
                            "gms_marked": False,
                            "match": {
                                # "prefix": "<redacted-ip>/24",
                                # "ospf_tag": "789",
                                "src_proto": "ospf"
                            },
                            "set": {
                                # "bgp_lcl_pref": "1",
                                # "bgp_med": "2",
                                # "bgp_community": "34:56",
                                # "nhop_addr": "<redacted-ip>",
                                # "bgp_asn_prepend_cnt": "7",
                                "action": "permit"
                            }
                        },
                        "40": {
                            "self": 40,
                            "comment": "bgp_out_40",
                            "enabled": True,
                            "gms_marked": False,
                            "match": {
                                # "prefix": "<redacted-ip>/24",
                                # "comm_flt": "123:45",
                                "src_proto": "subshare"
                            },
                            "set": {
                                # "bgp_lcl_pref": "1234",
                                # "bgp_med": "56",
                                # "bgp_community": "789:100",
                                # "nhop_addr": "<redacted-ip>",
                                # "bgp_asn_prepend_cnt": "9",
                                "action": "permit"
                            }
                        },
                        "50": {
                            "self": 50,
                            "comment": "bgp_out_50",
                            "enabled": True,
                            "gms_marked": False,
                            "match": {
                                # "prefix": "<redacted-ip>/24",
                                # "comm_flt": "333:444",
                                "src_proto": "ss-bgp"
                            },
                            "set": {
                                # "bgp_lcl_pref": "234",
                                # "bgp_med": "56",
                                # "bgp_community": "78:90",
                                # "nhop_addr": "<redacted-ip>",
                                # "bgp_asn_prepend_cnt": "10",
                                "action": "permit"
                            }
                        },
                        "60": {
                            "self": 60,
                            "comment": "bgp_out_60",
                            "enabled": True,
                            "gms_marked": False,
                            "match": {
                                # "prefix": "<redacted-ip>/24",
                                # "ospf_tag": "4567",
                                "src_proto": "ss-ospf"
                            },
                            "set": {
                                # "bgp_lcl_pref": "888",
                                # "bgp_med": "99",
                                # "bgp_community": "101:102",
                                # "nhop_addr": "<redacted-ip>",
                                # "bgp_asn_prepend_cnt": "3",
                                "action": "permit"
                            }
                        }
                    }
                },
                'bgp_103_out': {
                    "map_type": "bgp-outbound",
                    "prio": {
                        "10": {
                            "self": 10,
                            "comment": "bgp_out_10",
                            "enabled": True,
                            "gms_marked": False,
                            "match": {
                                # "prefix": "<redacted-ip>/24",
                                "src_proto": "local"
                            },
                            "set": {
                                # "bgp_lcl_pref": "123",
                                # "bgp_med": "45",
                                # "bgp_community": "678:90",
                                # "nhop_addr": "<redacted-ip>",
                                # "bgp_asn_prepend_cnt": "1",
                                "action": "permit"
                            }
                        },
                        "20": {
                            "self": 20,
                            "comment": "bgp_out_20",
                            "enabled": True,
                            "gms_marked": False,
                            "match": {
                                # "prefix": "<redacted-ip>/24|<redacted-ip>/24",
                                # "comm_flt": "123:45|678:90",
                                "src_proto": "bgp"
                            },
                            "set": {
                                # "bgp_lcl_pref": "12",
                                # "bgp_med": "3",
                                # "bgp_community": "4:5",
                                # "nhop_addr": "<redacted-ip>",
                                # "bgp_asn_prepend_cnt": "6",
                                "action": "permit"
                            }
                        },
                        "30": {
                            "self": 30,
                            "comment": "bgp_out_30",
                            "enabled": True,
                            "gms_marked": False,
                            "match": {
                                # "prefix": "<redacted-ip>/24",
                                # "ospf_tag": "789",
                                "src_proto": "ospf"
                            },
                            "set": {
                                # "bgp_lcl_pref": "1",
                                # "bgp_med": "2",
                                # "bgp_community": "34:56",
                                # "nhop_addr": "<redacted-ip>",
                                # "bgp_asn_prepend_cnt": "7",
                                "action": "permit"
                            }
                        },
                        "40": {
                            "self": 40,
                            "comment": "bgp_out_40",
                            "enabled": True,
                            "gms_marked": False,
                            "match": {
                                # "prefix": "<redacted-ip>/24",
                                # "comm_flt": "123:45",
                                "src_proto": "subshare"
                            },
                            "set": {
                                # "bgp_lcl_pref": "1234",
                                # "bgp_med": "56",
                                # "bgp_community": "789:100",
                                # "nhop_addr": "<redacted-ip>",
                                # "bgp_asn_prepend_cnt": "9",
                                "action": "permit"
                            }
                        },
                        "50": {
                            "self": 50,
                            "comment": "bgp_out_50",
                            "enabled": True,
                            "gms_marked": False,
                            "match": {
                                # "prefix": "<redacted-ip>/24",
                                # "comm_flt": "333:444",
                                "src_proto": "ss-bgp"
                            },
                            "set": {
                                # "bgp_lcl_pref": "234",
                                # "bgp_med": "56",
                                # "bgp_community": "78:90",
                                # "nhop_addr": "<redacted-ip>",
                                # "bgp_asn_prepend_cnt": "10",
                                "action": "permit"
                            }
                        },
                        "60": {
                            "self": 60,
                            "comment": "bgp_out_60",
                            "enabled": True,
                            "gms_marked": False,
                            "match": {
                                # "prefix": "<redacted-ip>/24",
                                # "ospf_tag": "4567",
                                "src_proto": "ss-ospf"
                            },
                            "set": {
                                # "bgp_lcl_pref": "888",
                                # "bgp_med": "99",
                                # "bgp_community": "101:102",
                                # "nhop_addr": "<redacted-ip>",
                                # "bgp_asn_prepend_cnt": "3",
                                "action": "permit"
                            }
                        }
                    }
                }
            },
            '1': {
                'bgp_308_out': {
                "map_type": "bgp-outbound",
                "prio": {
                    "10": {
                        "self": 10,
                        "comment": "bgp_out_10",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            # "prefix": "<redacted-ip>/24",
                            "src_proto": "local"
                        },
                        "set": {
                            # "bgp_lcl_pref": "123",
                            # "bgp_med": "45",
                            # "bgp_community": "678:90",
                            # "nhop_addr": "<redacted-ip>",
                            # "bgp_asn_prepend_cnt": "1",
                            "action": "permit"
                        }
                    },
                    "20": {
                        "self": 20,
                        "comment": "bgp_out_20",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            # "prefix": "<redacted-ip>/24|<redacted-ip>/24",
                            # "comm_flt": "123:45|678:90",
                            "src_proto": "bgp"
                        },
                        "set": {
                            # "bgp_lcl_pref": "12",
                            # "bgp_med": "3",
                            # "bgp_community": "4:5",
                            # "nhop_addr": "<redacted-ip>",
                            # "bgp_asn_prepend_cnt": "6",
                            "action": "permit"
                        }
                    },
                    "30": {
                        "self": 30,
                        "comment": "bgp_out_30",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            # "prefix": "<redacted-ip>/24",
                            # "ospf_tag": "789",
                            "src_proto": "ospf"
                        },
                        "set": {
                            # "bgp_lcl_pref": "1",
                            # "bgp_med": "2",
                            # "bgp_community": "34:56",
                            # "nhop_addr": "<redacted-ip>",
                            # "bgp_asn_prepend_cnt": "7",
                            "action": "permit"
                        }
                    },
                    "40": {
                        "self": 40,
                        "comment": "bgp_out_40",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            # "prefix": "<redacted-ip>/24",
                            # "comm_flt": "123:45",
                            "src_proto": "subshare"
                        },
                        "set": {
                            # "bgp_lcl_pref": "1234",
                            # "bgp_med": "56",
                            # "bgp_community": "789:100",
                            # "nhop_addr": "<redacted-ip>",
                            # "bgp_asn_prepend_cnt": "9",
                            "action": "permit"
                        }
                    },
                    "50": {
                        "self": 50,
                        "comment": "bgp_out_50",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            # "prefix": "<redacted-ip>/24",
                            # "comm_flt": "333:444",
                            "src_proto": "ss-bgp"
                        },
                        "set": {
                            # "bgp_lcl_pref": "234",
                            # "bgp_med": "56",
                            # "bgp_community": "78:90",
                            # "nhop_addr": "<redacted-ip>",
                            # "bgp_asn_prepend_cnt": "10",
                            "action": "permit"
                        }
                    },
                    "60": {
                        "self": 60,
                        "comment": "bgp_out_60",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            # "prefix": "<redacted-ip>/24",
                            # "ospf_tag": "4567",
                            "src_proto": "ss-ospf"
                        },
                        "set": {
                            # "bgp_lcl_pref": "888",
                            # "bgp_med": "99",
                            # "bgp_community": "101:102",
                            # "nhop_addr": "<redacted-ip>",
                            # "bgp_asn_prepend_cnt": "3",
                            "action": "permit"
                        }
                    }
                }
            }
            }
        }
        self.rtmap_subsh = {
            '0': {
                'custom_rtmap_to_subsh': {
                "map_type": "subshare-out",
                "prio": {
                    "10": {
                        "self": 10,
                        "comment": "subshare_10",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            # "prefix": "<redacted-ip>/24",
                            "src_proto": "local"
                        },
                        "set": {
                            # "metric": "50",
                            "action": "permit"
                        }
                    },
                    "20": {
                        "self": 20,
                        "comment": "subshare_20",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            # "prefix": "<redacted-ip>/24",
                            # "comm_flt": "777:888",
                            "src_proto": "bgp"
                        },
                        "set": {
                            # "metric": "50",
                            "action": "permit"
                        }
                    },
                    "30": {
                        "self": 30,
                        "comment": "subshare_30",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            # "prefix": "<redacted-ip>/24",
                            # "ospf_tag": "7788",
                            "src_proto": "ospf"
                        },
                        "set": {
                            # "metric": "50",
                            "action": "permit"
                        }
                    }
                }
            }
            },
            '1': {
                'custom_rtmap_to_subsh': {
                    "map_type": "subshare-out",
                    "prio": {
                        "10": {
                            "self": 10,
                            "comment": "subshare_10",
                            "enabled": True,
                            "gms_marked": False,
                            "match": {
                                # "prefix": "<redacted-ip>/24",
                                "src_proto": "local"
                            },
                            "set": {
                                # "metric": "50",
                                "action": "permit"
                            }
                        },
                        "20": {
                            "self": 20,
                            "comment": "subshare_20",
                            "enabled": True,
                            "gms_marked": False,
                            "match": {
                                # "prefix": "<redacted-ip>/24",
                                # "comm_flt": "777:888",
                                "src_proto": "bgp"
                            },
                            "set": {
                                # "metric": "50",
                                "action": "permit"
                            }
                        },
                        "30": {
                            "self": 30,
                            "comment": "subshare_30",
                            "enabled": True,
                            "gms_marked": False,
                            "match": {
                                # "prefix": "<redacted-ip>/24",
                                # "ospf_tag": "7788",
                                "src_proto": "ospf"
                            },
                            "set": {
                                # "metric": "50",
                                "action": "permit"
                            }
                        }
                    }
                }
            }
        }
        self.rtmap_ospf = {
            '0': {
                'custom_rtmap_to_ospf': {
                    "map_type": "ospf-out",
                    "prio": {
                        "10": {
                            "self": 10,
                            "comment": "ospf_10",
                            "enabled": True,
                            "gms_marked": False,
                            "match": {
                                # "prefix": "<redacted-ip>/24",
                                "src_proto": "local"
                            },
                            "set": {
                                # "ospf_tag": "789",
                                # "ospf_rtype": "1",
                                # "metric": "101",
                                "action": "permit"
                            }
                        },
                        "20": {
                            "self": 20,
                            "comment": "ospf_20",
                            "enabled": True,
                            "gms_marked": False,
                            "match": {
                                # "prefix": "<redacted-ip>/24",
                                # "comm_flt": "789:101",
                                "src_proto": "bgp"
                            },
                            "set": {
                                # "ospf_tag": "234",
                                # "ospf_rtype": "2",
                                # "metric": "67",
                                "action": "permit"
                            }
                        },
                        "30": {
                            "self": 30,
                            "comment": "ospf_30",
                            "enabled": True,
                            "gms_marked": False,
                            "match": {
                                # "prefix": "<redacted-ip>/24",
                                # "comm_flt": "89:1010",
                                # "ospf_tag": "2345",
                                "src_proto": "subshare"
                            },
                            "set": {
                                # "ospf_tag": "6789",
                                # "ospf_rtype": "1",
                                # "metric": "101",
                                "action": "permit"
                            }
                        }
                    }
                }
            },
            '1': {
                'custom_rtmap_to_ospf': {
                "map_type": "ospf-out",
                "prio": {
                    "10": {
                        "self": 10,
                        "comment": "ospf_10",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            # "prefix": "<redacted-ip>/24",
                            "src_proto": "local"
                        },
                        "set": {
                            # "ospf_tag": "789",
                            # "ospf_rtype": "1",
                            # "metric": "101",
                            "action": "permit"
                        }
                    },
                    "20": {
                        "self": 20,
                        "comment": "ospf_20",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            # "prefix": "<redacted-ip>/24",
                            # "comm_flt": "789:101",
                            "src_proto": "bgp"
                        },
                        "set": {
                            # "ospf_tag": "234",
                            # "ospf_rtype": "2",
                            # "metric": "67",
                            "action": "permit"
                        }
                    },
                    "30": {
                        "self": 30,
                        "comment": "ospf_30",
                        "enabled": True,
                        "gms_marked": False,
                        "match": {
                            # "prefix": "<redacted-ip>/24",
                            # "comm_flt": "89:1010",
                            # "ospf_tag": "2345",
                            "src_proto": "subshare"
                        },
                        "set": {
                            # "ospf_tag": "6789",
                            # "ospf_rtype": "1",
                            # "metric": "101",
                            "action": "permit"
                        }
                    }
                }
            }
            }
        }
        # BGP, set VR2 peer ASN to be 100 to test iBGP
        self.bgp_on_sp = {
            '0': {
                # config: [EnableBGP, ASN, RouterID, GracefulRestart, MaxRestartTime, StalePathTime, ASPathPropagate]
                'config': ['enable', 100, self.ecva_wan0, 'disable', 120, 150, 'enable'],
                # neighbor: [ip, interface, asn, status, next-hop-self, inbound-map, outbound-map, ka, hold, pwd]
                'neighbor': [
                    [self.vr2_g2, 'wan1', 100, 'enable', 'enable', 'bgp_102_in', 'bgp_102_out', 30, 90, self.nbr_pwd],
                    [self.vr3_g1, 'lan0', 103, 'enable', 'enable', 'bgp_103_in', 'bgp_103_out', 30, 90, self.nbr_pwd]
                ],
                # subnet: user subnet
                'subnet': [(lab_credentials.get('ip_2623') + '/24')]
            },
            '1': {
                # config: [EnableBGP, ASN, RouterID, GracefulRestart, MaxRestartTime, StalePathTime, ASPathPropagate]
                'config': ['enable', 300, self.ecvc_wan0, 'disable', 120, 150, 'enable'],
                # neighbor: [ip, interface, asn, status, next-hop-self, inbound-map, outbound-map, ka, hold, pwd]
                'neighbor': [
                    [self.vr8_g2, 'wan1', 308, 'enable', 'enable', 'bgp_308_in', 'bgp_308_out', 30, 90, self.nbr_pwd]
                ],
                # subnet: user subnet
                'subnet': [(lab_credentials.get('ip_2624') + '/24')]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': 100,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 70,
                'neighbor': [
                    # neighbor: [nbr_ip, remote-as, pwd, ka, hold, weight, route-map]
                    [self.ecva_wan1, 100, self.nbr_pwd, 30, 90, 0, 'HJR']
                ],
                'route-map': [
                    # route-map: [route-map, community, as-path, local_pref, metric]
                    ['HJR', '1122:3344', '', 100, 70]
                ],
                # subnet: [subnet, next-hop]
                'subnet': [(lab_credentials.get('ip_2714')), self.vr4_g1]
            },
            '1': {
                'asn': 103,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 70,
                'neighbor': [
                    # neighbor: [nbr_ip, remote-as, pwd, ka, hold, weight, route-map]
                    [self.ecva_lan0, 100, self.nbr_pwd, 30, 90, 0, 'HJR']
                ],
                'route-map': [
                    # route-map: [route-map, community, as-path, local_pref, metric]
                    ['HJR', '556:778 889:991', '', 100, 70]
                ],
                # subnet: [subnet, next-hop]
                'subnet': [(lab_credentials.get('ip_2732')), self.vr4_g1]
            },
            '3': {
                'asn': 308,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 70,
                'neighbor': [
                    # neighbor: [nbr_ip, remote-as, pwd, ka, hold, weight, route-map]
                    [self.ecvc_wan1, 300, self.nbr_pwd, 30, 90, 0, 'HJR']
                ],
                'route-map': [
                    # route-map: [route-map, community, as-path, local_pref, metric]
                    ['HJR', '8972:9981', '', 100, 70]
                ],
                # subnet: [subnet, next-hop]
                'subnet': [(lab_credentials.get('ip_2970')), self.vr9_g1]
            }
        }
        # OSPF
        # ospf_on_sp: key is appliance session index
        # ospf: Enable/Disable OSPF
        # router_id: Router ID
        # route_map: Redistribute routes to OSPF
        # interfaces:
        # [if_name, area_id, cost, priority, admin_status, hello_int, dead_int, tt_delay, rt_int, auth, comment]
        # Auth could be: ['None'] / ['Text', 'Authentication Key'] / ['MD5','MD5 Key','MD5 Password']
        self.ospf_on_sp = {
            '0': {
                'ospf': 'enable',
                'router_id': self.ecva_wan0,
                'route_map': 'custom_rtmap_to_ospf',
                'interfaces': [
                    ['lan1', (lab_credentials.get('ip_0004')), 1, 1, 'enable', 10, 20, 1, 4, ['None'], '']
                ]
            },
            '1': {
                'ospf': 'enable',
                'router_id': self.ecvc_wan0,
                'route_map': 'custom_rtmap_to_ospf',
                'interfaces': [
                    ['lan0', (lab_credentials.get('ip_0005')), 1, 1, 'enable', 10, 20, 1, 4, ['None'], '']
                ]
            }
        }
        # ospf_on_vr: key is vr session index
        # process_id: Process ID
        # router_id: Router ID
        # redistribute: [[Type, Metric, Tag, Route-Map]]
        # route-map: [[route-map, community, as-path, local_pref, metric]]
        # auth could be:
        # [area_id, 'None', 'Interface']
        # [area_id, 'Text', 'Key', 'Interface']
        # [area_id, 'MD5', 'Key', 'Pwd', 'Interface']
        # network: [[prefix, Netmask or Wildcard Mask, area_id]]
        # subnet: [static, next-hop]
        self.ospf_on_vr = {
            '2': {
                'process_id': 10,
                'router_id': self.vr4_g1,
                'redistribute': [
                    ['static', 41, 8241, 'OSPF_ADV_Static'],
                    ['connected', 42, 8242, 'OSPF_ADV_Connected']
                ],
                'route-map': [
                    ['OSPF_ADV_Static', '141:441', '', 100, 41],
                    ['OSPF_ADV_Connected', '242:442', '', 100, 42]
                ],
                'auth': [
                    [10, 'None', 'GigabitEthernet1']
                ],
                'network': [
                    [(lab_credentials.get('ip_1251')), ('0.0.0.255'), 10]
                ],
                'subnet': [(lab_credentials.get('ip_2667')), self.vr1_g2]
            },
            '4': {
                'process_id': 20,
                'router_id': self.vr9_g1,
                'redistribute': [
                    ['static', 91, 8491, 'OSPF_ADV_Static'],
                    ['connected', 92, 8492, 'OSPF_ADV_Connected']
                ],
                'route-map': [
                    ['OSPF_ADV_Static', '414:491', '', 100, 91],
                    ['OSPF_ADV_Connected', '424:492', '', 100, 92]
                ],
                'auth': [
                    [20, 'None', 'GigabitEthernet1']
                ],
                'network': [
                    [(lab_credentials.get('ip_1265')), ('0.0.0.255'), 20]
                ],
                'subnet': [(lab_credentials.get('ip_2682')), self.vr7_g2]
            }
        }
        # Subnet Sharing
        self.subnet_shared_matrix = {
            '0': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_rtmap': 'custom_rtmap_to_subsh',
                'adv_local_asn': 'disable',
                'adv_bgp_community': ['disable', '123:345']
            },
            '1': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_rtmap': 'custom_rtmap_to_subsh',
                'adv_local_asn': 'disable',
                'adv_bgp_community': ['disable', '678:999']
            }
        }
        # Initialize settings
        self.init_subnet_sharing = 0
        self.init_bgp = 0
        self.init_ospf = 0
        self.init_tunnel = 0
        self.init_teardown = 0
        self.init()
        # SP session
        if len(self.sp_names) > 0:
            for name in self.sp_names:
                sp_conf = ApMgmGlobals.getApplianceByIndex(name)
                self.sps.append(sp_conf)
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            # sp_version = getApplianceVersion(self.spsessions[0], 'full')
            # self.step.genInfo("VXOA version: %s" % sp_version)
        # VR session
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        # TG session
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # Check if is VXOA 8.2.1.x+
        self.is_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))
        self.is_8303 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0372')))

    def before(self):
        pass

    def createTunnels(self):
        if len(self.tunnels) > 0:
            # Delete all exist tunnels
            self.step.genStep("Delete all exist tunnels")
            deleteTunnel(self.spsessions, wait_time=15)
            # Create new ones
            for sp, sess in enumerate(self.spsessions):
                self.step.genStep("Create tunnels on appliance %s." % self.sp_names[sp])
                for tn in self.tunnels:
                    if tn[-1] == sp:
                        sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                        # sess.execute("interface tunnel %s ipsec enable" % tn[0])
                        sess.execute("interface tunnel %s admin up" % tn[0])
            self.verifyTunnelsUpCount(self.spsessions, self.tunnels_count[0],
                                      loops=30,
                                      interval=15,
                                      passthroughinclude=False)

            # Tunnels are created and up/active
            # for sp, sess in enumerate(self.spsessions):
            #     exp_count = self.tunnels_count[sp]
            #     self.step.genStep("Verify %s tunnels are created and up/active on %s." % (exp_count, self.sp_names[sp]))
            #     count = 0
            #     for j in range(30):
            #         response = sess.execute("show tunnel summary")
            #         count = response.count("Up -")
            #         self.step.genInfo("%s tunnels are created and up/active." % count)
            #         if count == exp_count:
            #             break
            #         time.sleep(10)
            #     assert_equal(count, exp_count)

    def verifyTunnelsUpCount(
            self,
            spsessions,
            max_tun,
            loops=30,
            interval=15,
            passthroughinclude=False):
        # Verify tunnels are created and up - active
        # The number of "Up - Active" should be equal to the number of tunnels
        self.step.genStep("Verify tunnels are created and up/active.")
        for sess in spsessions:
            enough_tunnels = False
            for i in range(loops):
                sess.execute("no cli session paging enable")
                response = sess.execute("show tunnel summary")
                count1 = response.count("Up - ")
                count2 = response.count("passThrough_")
                if passthroughinclude:
                    count = count1
                    logging.info(
                        "%s tunnels are created and up/active." %
                        count)
                else:
                    count = count1 - count2
                    if count > 0:
                        logging.info(
                            "%s tunnels are created and up/active except passThrough tunnels." %
                            count)
                    else:
                        logging.info("0 tunnels are created and up/active.")
                if count == max_tun:
                    enough_tunnels = True
                    break
                time.sleep(interval)
            assert_true(
                enough_tunnels,
                "Expected number of up tunnels are not setup.")

    def configBGPOnVR(self):
        if len(self.bgp_on_vr) > 0:
            for key in self.bgp_on_vr:
                vr_name = self.vr_names[int(key)]
                vr_sess = self.vrs[int(key)]['vr_sess']
                vr_bgp = self.bgp_on_vr[str(key)]
                vr_sn = self.bgp_on_vr[str(key)]['subnet'][0]
                vr_nh = self.bgp_on_vr[str(key)]['subnet'][1]
                self.step.genStep("Configure BGP on VR: %s" % vr_name)
                configVRBGPEnhanced(vr_sess, vr_bgp)
                self.step.genStep("Config a special Static routes %s on VR: %s" % (vr_sn, vr_name))
                configVRRoutes(vr_sess, vr_sn, vr_nh)

    def configBGPOnSP(self):
        if len(self.bgp_on_sp) > 0:
            for key in self.bgp_on_sp:
                sp = int(key)
                sp_bgp = self.bgp_on_sp[str(key)]
                self.step.genStep("Config BGP Inbound Route-Map on appliance: %s" % self.sp_names[sp])
                self.BGPCli.configBGPInboundRouteMap(sp, self.rtmap_bgp_in[str(sp)])
                time.sleep(2)
                self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[sp])
                self.BGPCli.configBGPOutboundRouteMap(sp, self.rtmap_bgp_out[str(sp)])
                time.sleep(2)
                self.step.genStep("Config BGP Peers on appliance: %s" % self.sp_names[sp])
                self.BGPCli.configBGP821x(sp, self.spsessions[sp], sp_bgp['config'], sp_bgp['neighbor'], self.bgp_phase)

    def configOSPFOnVR(self):
        if len(self.ospf_on_vr) > 0:
            for key in self.ospf_on_vr:
                vr_name = self.vr_names[int(key)]
                vr_sess = self.vrs[int(key)]['vr_sess']
                vr_ospf = self.ospf_on_vr[str(key)]
                vr_sn = self.ospf_on_vr[str(key)]['subnet'][0]
                vr_nh = self.ospf_on_vr[str(key)]['subnet'][1]
                self.step.genStep("Configure OSPF on VR: %s" % vr_name)
                configVROSPF(vr_sess, vr_ospf)
                self.step.genStep("Config a static route [%s next-hop %s] on VR: %s" % (vr_sn, vr_nh, vr_name))
                configVRRoutes(vr_sess, vr_sn, vr_nh)

    def configOSPFOnSP(self):
        if len(self.ospf_on_sp) > 0:
            for key in self.ospf_on_sp:
                sp = int(key)
                sp_ospf = self.ospf_on_sp[str(key)]
                self.step.genStep("Config OSPF Outbound Route-Map on appliance: %s" % self.sp_names[sp])
                self.BGPCli.configOSPFOutboundRouteMap(sp, self.rtmap_ospf[str(sp)])
                time.sleep(2)
                self.step.genStep("Config OSPF on appliance: %s" % self.sp_names[sp])
                self.BGPCli.configOSPF821x(sp, self.spsessions[sp], sp_ospf)

    def configSubnetOnSP(self):
        if len(self.bgp_on_sp) > 0:
            for key in self.bgp_on_sp:
                sp = int(key)
                sn = self.bgp_on_sp[str(key)]['subnet']
                for subnet in sn:
                    self.step.genStep("Config user subnet [%s] on appliance %s" % (subnet, self.sp_names[sp]))
                    self.spsessions[sp].execute('no subnet %s' % subnet)
                    time.sleep(5)
                    self.spsessions[sp].execute('subnet %s' % subnet)

    def configSubnetSharedOnSP(self):
        if len(self.subnet_shared_matrix) > 0:
            for key in self.subnet_shared_matrix:
                ssm = self.subnet_shared_matrix[str(key)]
                sp = int(key)
                sess = self.spsessions[sp]
                self.step.genStep("Config subnet shared on appliance: %s" % self.sp_names[sp])

                self.step.genStep("%s 'Use shared subnet information'" % ssm['adv_subnet'])
                sess.execute("system auto-subnet %s" % ssm['adv_subnet'])

                self.step.genStep("%s 'Automatically advertise local LAN subnets'" % ssm['adv_local_lan'])
                sess.execute("system auto-subnet add-local-lan %s" % ssm['adv_local_lan'])
                self.step.genStep("%s 'Automatically advertise local WAN subnets'" % ssm['adv_local_wan'])
                sess.execute("system auto-subnet add-local-wan %s" % ssm['adv_local_wan'])

                # Redistribute routes to SD-WAN Fabric
                adv_rtmap = ssm['adv_rtmap']
                ret_ss_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sps[sp])
                logging.info("ret_ss_out(get): %s" % ret_ss_out)
                ret_ss_out[str(adv_rtmap)] = self.rtmap_subsh[str(sp)][str(adv_rtmap)]
                logging.info("ret_ss_out(post): %s" % ret_ss_out)
                res_ss_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, ret_ss_out, self.sps[sp])
                logging.info("res_ss_out: %s" % res_ss_out)
                time.sleep(2)
                sess.execute("system auto-subnet route-map %s outbound" % adv_rtmap)

                self.step.genStep("%s 'Include BGP Local ASN to routes sent to SD-WAN Fabric'" % ssm['adv_local_asn'])
                adv_asn_x = 'no' if ssm['adv_local_asn'] == 'disable' else ''
                sess.execute('%s system auto-subnet add-local-asn' % adv_asn_x)

                self.step.genStep("%s 'Tag BGP Communities to routes sent to SD-WAN Fabric'" % ssm['adv_bgp_community'][0])
                adv_comm_x = 'no' if ssm['adv_bgp_community'][0] == 'disable' else ''
                adv_comm_y = 'add-lcl-communities'
                sess.execute('%s system auto-subnet %s' % (adv_comm_x, adv_comm_y))
                sess.execute('system auto-subnet local-communities %s' % ssm['adv_bgp_community'][1])
                sess.execute('wr m')

    def exchangeWaitTime(self, wait_time=30):
        self.step.genStep("Sleep %s seconds for BGP session to be Established and exchange routes" % wait_time)
        time.sleep(wait_time)

    def verifyBGPStatus(self, sp=0, nbr='', exp_status='Established'):
        if nbr != '':
            self.step.genStep("Verify BGP Peer [%s] status should be expected: %s" % (nbr, exp_status))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[sp], nbr, exp_status)
            assert_true(ret)
        else:
            if len(self.bgp_on_sp) > 0:
                for key in self.bgp_on_sp:
                    sp = int(key)
                    name = self.sp_names[sp]
                    self.step.genStep("Verify BGP state on appliance: %s" % name)
                    for i, nbr in enumerate(self.bgp_on_sp[str(key)]['neighbor']):
                        self.step.genStep("Verify BGP Peer [%s] state should be expected: %s" % (nbr[0], exp_status))
                        ret = self.BGPCli.verifyBGPPeerState(self.spsessions[sp], nbr[0], exp_status)
                        assert_true(ret)

    def verifyOSPFStatus(self):
        if len(self.ospf_on_sp) > 0:
            for key in self.ospf_on_sp:
                sp = int(key)
                self.step.genStep("Verify OSPF on appliance: %s" % self.sp_names[sp])
                time.sleep(60)
                ospf_summary = self.spsessions[sp].execute('show ospf summary')
                ospf_enable = re.findall(r'OSPF Enabled\s+:\s+(.\w+)', ospf_summary, re.M)[0]
                ospf_state = re.findall(r'OSPF State\s+:\s+(.*\w+)', ospf_summary, re.M)[0]
                self.step.genStep("OSPF State: %s, Expected: Up/Unknown/ERROR-NO-MAP" % ospf_state)
                assert_true(ospf_state.strip() in ['Up', 'Unknown', 'ERROR-NO-MAP'])
                if ospf_enable == 'true':
                    exp_nbr_state = 'Full'
                    ospf_neighbors = self.spsessions[sp].execute('show ospf neighbors')
                    ospf_nbr_state = re.findall(r'Neighbor Operation Status\s+:\s+(.\w+)', ospf_neighbors, re.M)[0]
                    self.step.genStep("OSPF Neighbors State: %s, Expected: %s" % (ospf_nbr_state, exp_nbr_state))
                    assert_equal(ospf_nbr_state, exp_nbr_state)

    def verifyBGPRedistribution(self):
        pass

    def verifyOSPFRedistribution(self):
        pass

    def verifyRoutesRedistribution(self):
        pass

    def additionalTestingAndValidation(self):
        pass

    def setupTestScenarios(self):
        pass

    def systemVxoaRouteFilterTemp(self):
        if not self.is_821x:
            self.step.genInfo("This feature is supported on VXOA 8.2.1.x+")
        else:
            self.before()

            # if need to initialize subnet and subnet sharing
            if self.init_subnet_sharing == 1:
                self.configSubnetOnSP()
                self.configSubnetSharedOnSP()
            # if need to initialize bgp
            if self.init_bgp == 1:
                self.configBGPOnVR()
                self.configBGPOnSP()
            # if need to initialize ospf
            if self.init_ospf == 1:
                self.configOSPFOnVR()
                self.configOSPFOnSP()
            # if need to initialize tunnel
            if self.init_tunnel == 1:
                self.createTunnels()
            # setup test scenarios
            self.setupTestScenarios()
            # info exchange wait time
            self.exchangeWaitTime()
            # verify bgp status
            if self.init_bgp == 1:
                self.verifyBGPStatus()
            # if need to initialize
            if self.init_ospf == 1:
                self.verifyOSPFStatus()
            # validation part
            self.verifyBGPRedistribution()
            self.verifyOSPFRedistribution()
            self.verifyRoutesRedistribution()
            # run additional testing and validation
            self.additionalTestingAndValidation()

    def after(self):
        pass

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.after()

            if self.init_teardown == 1:
                if len(self.tunnels) > 0:
                    self.step.genStep("Remove tunnels")
                    deleteTunnel(self.spsessions, wait_time=10)

                self.step.genStep("Remove user subnet from SPs")
                for sp, sess in enumerate(self.spsessions):
                    self.step.genInfo("Clean Up static routes from SP: %s" % self.sp_names[sp])
                    applianceCliToShell(sess)
                    ret_subnet = sess.execute('sc sh run | grep subnet | grep dir', timeout=60)
                    logging.info("ret_subnet: %s" % ret_subnet)
                    applianceShellToCli(sess)
                    no_sn_cmd = []
                    if ret_subnet:
                        ret_rows = ret_subnet.splitlines()
                        for line in ret_rows:
                            sn_cmd = str(line.strip().split('interface')[0]).strip()
                            no_sn_cmd.append('no %s' % sn_cmd)
                    if len(no_sn_cmd) > 0:
                        logging.info("no_sn_cmd: %s" % no_sn_cmd)
                        list(map(lambda x: sess.execute(x, timeout=60), no_sn_cmd))

                self.step.genStep("Remove static routes from VRs")
                for key in self.bgp_on_vr:
                    vr_sess = self.vrs[int(key)]['vr_sess']
                    vr_sn = self.bgp_on_vr[str(key)]['subnet'][0]
                    configVRRoutes(vr_sess, vr_sn, '', 'remove')

                self.step.genStep("Disable BGP and/or OSPF")
                for sp, sess in enumerate(self.spsessions):
                    self.step.genStep("Disable BGP and/or OSPF on appliance %s" % self.sp_names[sp])
                    sess.execute('bgp disable')
                    sess.execute('bgp disable')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)