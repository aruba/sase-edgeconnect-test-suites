import lab_credentials
from unittest import TestCase

import pytest
import os,sys
from api.common.temp_dependency import *
from api.common.apmgm_dependency import *
from api.common.vrcli import *


pytestmark = [pytest.mark.ipv6_segmentation_dualstack,pytest.mark.test_31_ipv6_segmentation_with_wan_labels_on_ipv4_interfaces]

class test31ipv6segmentationdWithWanLabelsOnIPV4Interfaces(SystemVxoaIpv6SegmentationEdgeHaDualStack,TestCase):
    """
    Ipv6 Segmentation
    Description:Add Wan lables on ipv4 interfaces and ipv6 verify segmentation traffic over ipv4 tunnels
    Supported Version: <redacted-ip>+
    Category/group:routing
    Feature:ipv6 segmentation
    author: shankar

    steps:
        1. Verify ipv6 traffic with inter RED and Blue segment and inter Lan and default zone with hairpin at ECVA and
         traffic between spokes src ECVD- TGD and dst ECVC-TGC3
        2. Verify ipv6 traffic with intra BLUE segments and inter lan to lan zone with traffic between spokes dst TGA3- ECVA and src TGC3-ECVC
        3. Verify ipv6 traffic with Default segment to non default and inter zone with hairpin at ECVA and traffic between spokes dst TGD-ECVD and src TGC2 ECVC
        4. Verify ipv6 traffic with Default segments and inter zone with src TGA1- ECVA and dst ECVC TGC2.
        5. Verify ipv6 internet traffic with Default segments and inter zone with TGC2- ECVC and  wan interface with dhcp.
        6. Verify ipv6 internet traffic with Red segments and intra zone with TGD- ECVD and  Hairping in ECVA.

    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.components = ApMgmGlobals.getTestbed().testbed["components"]
        self.tb_para = ApMgmGlobals.getTestbed().testbed["parameters"]
        self.tg_names = ["SQA-AUTO23-TGA1", "SQA-AUTO23-TGA3","SQA-AUTO23-TGB1","SQA-AUTO23-TGC2","SQA-AUTO23-TGC3","SQA-AUTO23-TGD1"]
        self.sp_names = ["SQA-AUTO23-ECVA", "SQA-AUTO23-ECVB","SQA-AUTO23-ECVC","SQA-AUTO23-ECVD"]
        self.vr_names = ["SQA-AUTO23-VR1"]
        self.default_vrf="Default"
        self.segments=self.drive_data['all_segments']
        self.zone=self.drive_data['all_zones']
        self.wan_interface=["wan0","wan1","wan2"]
        self.lan_interface=["lan0","lan2"]
        self.src_ip=self.tb_para["TGA1-ETH1"]
        self.dest_ip=self.tb_para["TGB1-ETH1"]
        self.overlay_name="ipv6_segment"
        self.traffic_type = "ping"
        self.ip_type = 'ipv6'
        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecva_dep.json") as f:
            data = f.read()
        self.eca_dep_data = json.loads(data)
        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecvb_dep.json") as f:
            data = f.read()
        self.ecb_dep_data = json.loads(data)
        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecvc_dep.json") as f:
            data = f.read()
        self.ecc_dep_data = json.loads(data)
        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecvd_dep.json") as f:
            data = f.read()
        self.ecd_dep_data = json.loads(data)

        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecva_ha_data.json") as f:
            data = f.read()
        self.ecva_ha_data = json.loads(data)
        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecvb_ha_data.json") as f:
            data = f.read()
        self.ecvb_ha_data = json.loads(data)
        self.ecva_dep_ha_config = [{
            "devNum": "rtr5",
            "ifName": "lan1",
            "applianceIPs": [
                {
                    "ip": (lab_credentials.get('ip_2854')),
                    "mask": 30,
                    "wanNexthop": (lab_credentials.get('ip_2855')),
                    "dhcp": False,
                    "lanSide": False,
                    "wanSide": True,
                    "label": "9",
                    "harden": 0,
                    "behindNAT": "none",
                    "maxBW": {
                        "inbound": 4000,
                        "outbound": 4000
                    },
                    "zone": 0,
                    "comment": "",
                    "vrf": 0,
                    "role": 0,
                    "proxy_arp": False,
                    "vlan": 100,
                    "intf_mode": "static"
                }
            ]
        },
            {
                "devNum": "rtr6",
                "ifName": "lan1",
                "applianceIPs": [
                    {
                        "ip": (lab_credentials.get('ip_2858')),
                        "mask": 30,
                        "wanNexthop": ("0.0.0.0"),
                        "dhcp": False,
                        "lanSide": True,
                        "wanSide": False,
                        "label": "",
                        "harden": 0,
                        "behindNAT": "none",
                        "maxBW": {},
                        "zone": 0,
                        "comment": "",
                        "vrf": 0,
                        "role": 0,
                        "proxy_arp": False,
                        "vlan": 101
                    },
                    {
                        "ip": (lab_credentials.get('ip_2861')),
                        "mask": 30,
                        "wanNexthop": ("0.0.0.0"),
                        "dhcp": False,
                        "lanSide": True,
                        "wanSide": False,
                        "label": "",
                        "harden": 0,
                        "behindNAT": "none",
                        "maxBW": {},
                        "zone": 0,
                        "comment": "",
                        "vrf": 0,
                        "role": 0,
                        "proxy_arp": False,
                        "vlan": 102
                    }
                ]
            }]

        self.ecvb_dep_ha_config = [{
            "devNum": "rtr4",
            "ifName": "lan1",
            "applianceIPs": [
                {
                    "ip": (lab_credentials.get('ip_2855')),
                    "mask": 30,
                    "wanNexthop": ("0.0.0.0"),
                    "dhcp": False,
                    "lanSide": True,
                    "wanSide": False,
                    "label": "",
                    "harden": 0,
                    "behindNAT": "none",
                    "maxBW": {},
                    "zone": 0,
                    "comment": "",
                    "vrf": 0,
                    "role": 0,
                    "proxy_arp": False,
                    "vlan": 100
                }
            ]
        },
            {
                "devNum": "rtr5",
                "ifName": "lan1",
                "applianceIPs": [
                    {
                        "ip": (lab_credentials.get('ip_2857')),
                        "mask": 30,
                        "wanNexthop": (lab_credentials.get('ip_2858')),
                        "dhcp": False,
                        "lanSide": False,
                        "wanSide": True,
                        "label": "8",
                        "harden": 0,
                        "behindNAT": "none",
                        "maxBW": {
                            "inbound": 4000,
                            "outbound": 4000
                        },
                        "zone": 0,
                        "comment": "",
                        "vrf": 0,
                        "role": 0,
                        "proxy_arp": False,
                        "vlan": 101,
                        "intf_mode": "static"
                    },
                    {
                        "ip": (lab_credentials.get('ip_2860')),
                        "mask": 30,
                        "wanNexthop": (lab_credentials.get('ip_2861')),
                        "dhcp": False,
                        "lanSide": False,
                        "wanSide": True,
                        "label": "2",
                        "harden": 0,
                        "behindNAT": "none",
                        "maxBW": {
                            "inbound": 4000,
                            "outbound": 4000
                        },
                        "zone": 0,
                        "comment": "",
                        "vrf": 0,
                        "role": 0,
                        "proxy_arp": False,
                        "vlan": 102,
                        "intf_mode": "static"
                    }
                ]
            }]

    def test_31_ipv6_segmentation_with_wan_labels_on_ipv4_interfaces(self):
        self.step.genStep("update overlay with wan lables of ipv4")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        postGmsRestSession(GmsRestURL.HAGROUPS, {})
        self.step.genStep("Restore Deployment page configuration in EC")
        appliancePostBySp(RestURL.DEPLOYMENT, self.eca_dep_data,self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.ecb_dep_data, self.sps[1])
        appliancePostBySp(RestURL.DEPLOYMENT, self.ecc_dep_data,self.sps[2])
        appliancePostBySp(RestURL.DEPLOYMENT, self.ecd_dep_data, self.sps[3])
        time.sleep(60)
        self.step.genInfo("Update Lables on IPV4 and ipv6 wan interfaces")
        self.update_deployment(self.sps[0],interface=self.lan_interface[1],segment=self.segments[0],zone=self.zone[1],label=self.lan2_label,sub_label=self.lan2_label)
        self.update_deployment(self.sps[0], interface=self.lan_interface[0], segment="Default", zone=self.zone[0], label=self.lan0_label, sub_label=self.lan0_label)
        self.update_deployment(self.sps[0], interface=self.wan_interface[0], label=self.wan0_ipv4_label, sub_label="")
        self.update_deployment(self.sps[0], interface=self.wan_interface[1], label="",sub_label=self.wan1_label)
        self.update_deployment(self.sps[1], interface=self.wan_interface[0], label=self.wan1_ipv4_label,sub_label="")
        self.update_deployment(self.sps[2], interface=self.wan_interface[2], label=self.wan1_ipv4_label, sub_label="")
        self.update_deployment(self.sps[2], interface=self.wan_interface[0], label=self.wan0_ipv4_label, sub_label="")
        self.update_deployment(self.sps[2], interface=self.wan_interface[1], label="",sub_label=self.wan1_label)
        self.update_deployment(self.sps[2], interface=self.lan_interface[1], segment=self.segments[0],zone=self.zone[1], label=self.lan2_label,sub_label=self.lan2_label)
        self.update_deployment(self.sps[2], interface=self.lan_interface[0], segment="Default", zone=self.zone[0],label=self.lan0_label, sub_label=self.lan0_label)
        self.update_deployment(self.sps[3], interface=self.lan_interface[0], segment=self.segments[1],zone="Default", label=self.lan0_label,sub_label=self.lan0_label)
        self.update_deployment(self.sps[3], interface=self.wan_interface[0], label=self.wan0_ipv4_label, sub_label="")
        time.sleep(60)
        fallback = "3"
        acl = "Overlay_" + self.overlay_name
        overlay_acl = "overlayAcl"
        value_acl = """{\"data\":{\"""" + acl + """\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"""

        BIOdetail = {"name": self.overlay_name,
                     "topology": {"topologyType": 2, "hubs": [self.nepks[0], self.nepks[1]], "useRegions": False,
                                  "externalHubs": []},
                     "match": {overlay_acl: value_acl}, "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                     "wanPorts": {"primary": [self.wan0_ipv4_label,self.wan1_ipv4_label], "backup": [self.wan1_label],
                                  "multiCrossConnect": {}},
                     "bondingPolicy": 2, "useBackupOnBrownout": False, "trafficClass": "1", "tunnelUsagePolicy": {},
                     "boostTraffic": False,
                     "overlayFallbackOption": fallback, "lanDscp": "trust-lan", "wanDscp": "be",
                     "internetPolicy": {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": [self.wan1_label],
                                                          "backup": []}},
                     "hubInternetPolicies": {self.nepks[0]: {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                                             "localBreakout": {"primary": [self.wan1_label],
                                                                               "backup": []}},
                                             self.nepks[1]: {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                                             "localBreakout": {"primary": [self.wan1_label],
                                                                               "backup": [self.wan1_sub_label]}
                                                             }
                                             }
                     }

        self.addOverlays(name=self.overlay_name,BIOdetail=BIOdetail)
        overlay_id=self.get_overlay_id(self.overlay_name)
        self.gmsrest.addApplyOverlays(nepk=self.apply_nepks, overlayid=overlay_id)
        self.update_ipsla_with_ipv6_dns()
        self.step.genStep("Configure HA")
        self.config_HA()
        self.step.genStep("configure HA on appliance ecva dna ecvb deployment page")
        self.updateDeploymentHA_config(sps=self.sps[0],data=self.ecva_dep_ha_config)
        self.updateDeploymentHA_config(sps=self.sps[1],data=self.ecvb_dep_ha_config)
        time.sleep(90)
        self.step.genStep("Verify tunnel status and count")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=6, loops=10, interval=15)
        self.verifyTunnelsUpCount([self.spsessions[2]], max_tun=8, loops=10, interval=15)
    
    
    def updateDeploymentHA_config(self,sps = None,data=None):
        post_flag = True
        devnums = []
        deployment = applianceGetBySp(RestURL.DEPLOYMENT, sps)
        for i in deployment["modeIfs"]:
            if "lan1" in i["ifName"]:
                post_flag = False
                break
            else:
                devnums.append(i["devNum"])

        if post_flag:
            # Extract the numeric part and find the max
            nums = [int(d[3:]) for d in devnums if d.startswith("rtr")]
            max_num = max(nums) if nums else 0
            next_devnums = [f"rtr{max_num + 1}", f"rtr{max_num + 2}"]
            for i in data:
                i["devNum"] = next_devnums.pop(0)
                for j in i["applianceIPs"]:
                    vlan=j.get("vlan")
                    logger.info("printing sps name")
                    logger.info(sps)
                    logger.info(sps["name"])
                    if vlan==100 and sps["name"]==self.sp_names[0]:
                        j["label"]=str(self.wan1_ipv4_label)
                    elif vlan==101 and sps["name"]==self.sp_names[1]:
                        j["label"]=str(self.wan0_ipv4_label)
                    elif vlan==102 and sps["name"]==self.sp_names[1]:
                        j["label"]=str(self.wan1_label)
                    else:
                        j["label"] = j.get("label","")
                logger.info(i)
                deployment["modeIfs"].append(i)
            deployment["sysConfig"]["haIf"]="lan1"
            self.step.genStep("Posting new HA interfaces to deployment page")
            ret = appliancePostBySp(RestURL.DEPLOYMENT, deployment, sps)
            self.step.genInfo("Post API return value: %s" % ret)
        else:
            logger.info("HA config on lan1 ia already present, skipping post")

    def tearDown(self):
        self.spsessions[2].execute("no interface wan0 shutdown")
        self.spsessions[2].execute("no interface wan1 shutdown")
        self.update_ipsla_vrrp_monitor(self.sps[1])
        self.delete_ipsla_vrrp_monitor(self.sps[0])
        clearAllTgInfos(self.tgs)
        clearAllVRInfo(self.vrs)
        for ses in self.spsessions:
            ses.execute('active-flows reset-all')
            ses.close()

