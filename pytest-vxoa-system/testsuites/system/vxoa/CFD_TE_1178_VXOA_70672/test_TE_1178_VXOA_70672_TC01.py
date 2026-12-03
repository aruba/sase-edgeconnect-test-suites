import lab_credentials
import pytest

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.bgp_nfr,
    pytest.mark.systemtest_te_1178_vxoa_70672,
    pytest.mark.test_te_1178_vxoa_70672_tc01
]
class TestTE1178VXOA70672TC01(SystemVxoaVRFTemp, TestCase):
    """
    VXOA-xxxxx: Automation for CFD VXOA-70672 TE-1178
    author: rbaranwal
    Category/group: BGP
    CFD: TE-1178 VXOA 70672
    Supported version:
    Test Steps:
    1. Bring up BGP session on ECVA1(DUT) and learn route <redacted-ip>/32 from VR3 router
    2. Similarly, learn <redacted-ip>/32 route on ECVA2 from VR2 (either from OSPF or BGP) and subnet share ECVA1,
    Such that ECVA1 learned from local EBGP peers and SDWAN.
    3. Change the AD value of EBGP to 10 so that the preferred path to reach <redacted-ip>/32 is through EBGP.
    4. Now bring up the OSPF session btw ECVA1(LAN0) and VR1 interface and advertise routes.
    5. Configure Route-map, Expected is VR1 must learn routes redistributed from BGP  ( OSPF TAG 700 and Metric 250)
    """

    def setUp(self):
        self.testbed_name = ApMgmGlobals.getTestbed().name
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.vrf_init()
        self.lan_ips = self.drive_data['lan_ips']
        self.vr_nexthops = self.drive_data['vr_nexthops']
        self.vr_ips = self.drive_data['vr_ips']
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.vrs = createSpecificVRInfo(["VR1", "VR2", "VR4"])

    def configVR(self, vrsess, cmd_list=None):
        self.step.genInfo("Configuring VR")
        list(map(lambda x: vrsess.execute(x), cmd_list))

    def configureBGP(self, sp, routerID=(lab_credentials.get('ip_0149')), vrf_id='0', asn=2):
        json_data = {"enable":True,"asn":asn,"rtr_id":routerID,"graceful_restart_en":False,"max_restart_time":120,"stale_path_time":150,"remote_as_path_advertise":False}
        ret = appliancePostBySp(RestURL.VRF_BGP_CONFIG % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def disableBGP(self, sp, vrf_id='0'):
        json_data = {"enable": False}
        ret = appliancePostBySp(RestURL.VRF_BGP_CONFIG % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def configureBGPNeighbour(self, sp, interface, neighbour_ip, asn='2', vrf_id='0'):
        json_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % vrf_id, sp)
        json_data[neighbour_ip] = {"self":neighbour_ip,"remote_as":asn,"type":"Branch","next_hop_self":False,"password":"","enable":True,"ka":30,"hold":90,"lcl_interface":interface,"rtmap_inbound":"default_rtmap_bgp_inbound_br","rtmap_outbound":"default_rtmap_bgp_outbound_br"}
        ret = appliancePostBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def verifyBGPNeighbourState(self, sp, vrf_id='0'):
        json_data = applianceGetBySp(RestURL.VRF_BGP_STATE % vrf_id, sp)
        assert_true(json_data['neighbor']['neighborState'][0]['peer_state_str'] == 'Established')

    def configureOSPFonTG(self, tg):
        tg['tgsess'].execute('systemctl restart ospfd')
        resp = tg['tgsess'].execute('ps ax | grep ospf')
        assert_true('/usr/sbin/ospfd' in ' '.join(resp.split('\r\n')))

    def configureOSPF(self, sp, routerID=(lab_credentials.get('ip_0149')), vrf_id='0'):
        json_data = {"enable": True, "routerId": routerID, "redistMapToOSPF": "default_rtmap_to_ospf"}
        ret = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def disableOSPF(self, sp, routerID=(lab_credentials.get('ip_0149')), vrf_id='0'):
        json_data = {"enable": False, "routerId": routerID, "redistMapToOSPF": "default_rtmap_to_ospf"}
        ret = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def clearOSPFconfig(self, sp, routerID=(lab_credentials.get('ip_0149')), vrf_id='0'):
        json_data = {"enable": False, "routerId": routerID, "redistMapToOSPF": "default_rtmap_to_ospf"}
        ret = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def configureOSPFinterface(self, sp, interface, vrf_id="0"):
        json_data = {interface: {"self": interface, "cost": 1, "area": ("0.0.0.0"), "priority": 1, "transmitDelay": 1,
                   "retransmitInterval": 4, "helloInterval": 10, "deadInterval": 40, "authType": "None",
                   "adminStatus": True}}
        ret = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def clearConfiguredOSPFinterfaces(self, sp, vrf_id="0"):
        json_data = {}
        ret = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def verifyOSPFNeighbour(self, sp, vrf_id='0'):
        json_data = applianceGetBySp(RestURL.VRF_OSPF_NEIGHBOR_STATE % vrf_id, sp)
        self.step.genInfo(json_data)
        assert_true(json_data['neighborState'][0]['neighbor_state'] == 'Full')

    def configVR(self, vrsess, cmd_list=None):
        self.step.genInfo("Configuring VR")
        list(map(lambda x: vrsess.execute(x), cmd_list))

    def test_te_1178_vxoa_70672_tc01(self):
        self.step.genInfo("Configure OSPF on VR VR1")
        cmd_list = ["conf t",
                    "router ospf 100",
                    ("router-id " + lab_credentials.get('ip_0047')),
                    ("network " + lab_credentials.get('ip_2028') + " 0.0.0.255 area 0.0.0.0"),
                    "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list)

        self.step.genInfo("Configure BGP on VR VR2")
        cmd_list = ["conf t",
                    "router bgp 205",
                    "redistribute static",
                    "neighbor %s remote-as 65534" % self.lan_ips[0],
                    "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list)

        self.step.genInfo("Configure BGP on VR VR4")
        cmd_list = ["conf t",
                    "router bgp 305",
                    "redistribute static",
                    "neighbor %s remote-as 65533" % self.lan_ips[1],
                    "end"]
        self.configVR(self.vrs[2]['vr_sess'], cmd_list)

        self.step.genInfo("Enable Subnet sharing on both the appliances")
        self.enableSubnetSharing()
        self.step.genInfo("Crete BIO Catchall")
        self.createBIO()
        self.applyBIO()

        self.step.genInfo("Enable route redistribution for BGP learned routes")
        subshare_out = {
                "default_rtmap_to_subsh": {
                    "map_type": "subshare-out",
                    "prio": {
                        "65505": {
                            "set": {
                                "action": "permit"
                            },
                            "match": {
                                "src_proto": "local"
                            },
                            "comment": "",
                            "gms_marked": False,
                            "enabled": True
                        },
                        "65525": {
                            "set": {
                                "action": "permit"
                            },
                            "match": {
                                "src_proto": "ospf"
                            },
                            "comment": "",
                            "gms_marked": False,
                            "enabled": True
                        },
                        "65535": {
                            "set": {
                                "action": "permit"
                            },
                            "match": {
                                "src_proto": "bgp"
                            },
                            "comment": "",
                            "gms_marked": False,
                            "enabled": True
                        }
                    }
                }
            }
        self.def_subshare_out_sp1 = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sp1)
        self.def_subshare_out_sp2 = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sp2)
        appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, subshare_out, self.sp1)
        appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, subshare_out, self.sp2)

        self.step.genInfo("Configure static route on vr VR2")
        cmd_list = ["conf t",
                    "ip route " + (lab_credentials.get('ip_2601') + " 255.255.255.255 ") + self.vr_nexthops[0],
                    "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list)

        self.step.genInfo("Configure static route on VR VR4")
        cmd_list = ["conf t",
                    "ip route " + (lab_credentials.get('ip_2601') + " 255.255.255.255 ") + self.vr_nexthops[1],
                    "end"]
        self.configVR(self.vrs[2]['vr_sess'], cmd_list)

        self.step.genInfo("Configure BGP on appliance sp1")
        self.configureBGP(self.sp1, routerID=(lab_credentials.get('ip_0381')), asn=65534)
        self.configureBGPNeighbour(self.sp1, "wan2", self.vr_ips[0], asn='205')

        self.step.genInfo("Configure BGP on appliance sp2")
        self.configureBGP(self.sp2, routerID=(lab_credentials.get('ip_0265')), asn=65533)
        self.configureBGPNeighbour(self.sp2, "lan1", self.vr_ips[1], asn='305')

        time.sleep(140)

        self.verifyBGPNeighbourState(self.sp1)
        self.verifyBGPNeighbourState(self.sp2)

        self.step.genInfo("Updating Admin distance")
        self.def_admin_distance_data = applianceGetBySp(RestURL.ADMIN_DISTANCE, self.sp1)
        admin_distance_data = {"local":1,"ebgp":10,"sub_shared":10,"sub_shared_bgp":10,
                               "sub_shared_ospf":15,"ospf":110,"ibgp":200}
        ret = appliancePostBySp(RestURL.ADMIN_DISTANCE, admin_distance_data, self.sp1)

        rtmap_bgp_in = {
                            "default_rtmap_bgp_inbound_br": {
                                "map_type": "bgp-inbound",
                                "prio": {
                                    "20": {
                                        "set": {
                                            "bgp_med": "3",
                                            "action": "permit"
                                        },
                                        "match": {
                                            "src_proto": "bgp"
                                        },
                                        "comment": "",
                                        "gms_marked": False,
                                        "enabled": True
                                    },
                                    "65535": {
                                        "set": {
                                            "action": "permit",
                                            "bgp_lcl_pref": "100"
                                        },
                                        "match": {
                                            "src_proto": "bgp"
                                        },
                                        "comment": "",
                                        "gms_marked": False,
                                        "enabled": True
                                    }
                                }
                            },
                            "default_rtmap_bgp_inbound_pe": {
                                "map_type": "bgp-inbound",
                                "prio": {
                                    "65535": {
                                        "set": {
                                            "action": "permit",
                                            "bgp_lcl_pref": "100"
                                        },
                                        "match": {
                                            "src_proto": "bgp"
                                        },
                                        "comment": "",
                                        "gms_marked": False,
                                        "enabled": True
                                    }
                                }
                            }
                        }
        self.def_rtmap_bgp_in = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.sp1)
        ret_bgp = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, rtmap_bgp_in, self.sp1)

        rtmap_ospf_out = {
                    "default_rtmap_to_ospf": {
                        "map_type": "ospf-out",
                        "prio": {
                            "65501": {
                                "set": {
                                    "ospf_tag": "700",
                                    "metric": "250",
                                    "action": "permit"
                                },
                                "match": {
                                    "src_proto": "bgp"
                                },
                                "comment": "",
                                "gms_marked": False,
                                "enabled": True
                            },
                            "65505": {
                                "set": {
                                    "ospf_rtype": "2",
                                    "metric": "50",
                                    "action": "permit"
                                },
                                "match": {
                                    "src_proto": "local"
                                },
                                "comment": "",
                                "gms_marked": False,
                                "enabled": True
                            },
                            "65520": {
                                "set": {
                                    "ospf_tag": "100",
                                    "ospf_rtype": 2,
                                    "metric": "50",
                                    "action": "permit"
                                },
                                "match": {
                                    "src_proto": "subshare"
                                },
                                "comment": "",
                                "gms_marked": False,
                                "enabled": True
                            }
                        }
                    }
                }
        self.def_rtmap_ospf_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, self.sp1)
        ret_bgp = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, rtmap_ospf_out, self.sp1)

        self.configureOSPF(self.sp1, routerID=(lab_credentials.get('ip_0047')))
        self.configureOSPFinterface(self.sp1, "lan1")

        time.sleep(60)

        cmd = ("sh ip ospf database external " + lab_credentials.get('ip_2601'))
        output = self.vrs[0]['vr_sess'].execute(cmd)
        self.step.genInfo("Verification on VR")
        self.step.genInfo(output)

        assert_true("Metric: 250" in output)
        assert_true("External Route Tag: 700" in output)

    def tearDown(self):
        cmd_list = ["conf t",
                    "no router ospf 100",
                    "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list)

        cmd_list = ["conf t",
                    "no router bgp 205",
                    "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list)

        cmd_list = ["conf t",
                    "no router bgp 305",
                    "end"]
        self.configVR(self.vrs[2]['vr_sess'], cmd_list)
        self.removeBIO()

        appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.def_subshare_out_sp1, self.sp1)
        appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.def_subshare_out_sp2, self.sp2)
        appliancePostBySp(RestURL.ADMIN_DISTANCE, self.def_admin_distance_data, self.sp1)
        appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.def_rtmap_bgp_in, self.sp1)
        appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, self.def_rtmap_ospf_out, self.sp1)
        self.disableOSPF(self.sp1, routerID=(lab_credentials.get('ip_0047')))
        self.disableBGP(self.sp1)
        self.disableBGP(self.sp2)








