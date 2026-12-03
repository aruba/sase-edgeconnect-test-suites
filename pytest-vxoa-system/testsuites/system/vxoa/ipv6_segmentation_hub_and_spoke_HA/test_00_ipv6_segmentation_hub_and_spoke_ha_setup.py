import lab_credentials
import pytest
import os,sys
from api.common.temp_dependency import *
from api.common.apmgm_dependency import *
from api.common.vrcli import *


pytestmark = [pytest.mark.ipv6_segmentation_dualstack,pytest.mark.test_00_ipv6_segmentation_hub_and_spoke_ha_setup]
class test00ipv6segmentationhubandspokehasetup(SystemVxoaIpv6SegmentationEdgeHaDualStack,TestCase):
    """
    Ipv6 Segmentation dual stack EdgeHA setup
    Description:configure ipv6 segmentation with edge HA and hub and spoke
    Supported Version: <redacted-ip>+
    Category/group:routing
    Feature:ipv6 segmentation
    author: shankar

    steps:
        To configure ECVA and ECVB as HUB and Edge HA on lan1 interface, ECVC and ECVD as spoke appliances, all interfaces containing deual stack ip's
        1. Add interface Lables MPLS1,INET1,MPLS2,INET2,MPLS3,INET3
        2.Add Segments Default,Blue,Red and enable subnet sharing on all segemnts
        3.Add zone an0_zone and lan2_zone
        4.Update deployment pages of all appliances ipv6 interfaces
            Ecva lan0 - lan0_zone and Default segment
            Ecva lan2- lan2_zone and Blue segment
            Ecva Wan0- wan0:1 ipv6 address MPLS2  - static IP
            Ecva wan1- wan1:1 ipv6- INET1 and wan1 ipv4 - INET2 - DHCPv4 and DHCPv6 - statefull SNAT
            Ecvb lan0 - Default and Default segment
            Ecvb lan2- Default zone and Default segment
            Ecvb Wan0- wan0:1 ipv6 address MPLS1 - static IP
            Ecvc lan0 - lan0_zone and Default segment
            Ecvc lan2- lan2_zone and Blue segment
            Ecvc Wan0- wan0:1 ipv6 address MPLS2  - static IP
            Ecvc Wan2- wan2:1 ipv6 address MPLS1  - static IP
            Ecvc wan1- wan1:1 ipv6- INET1 and wan1 ipv4 - INET2 - DHCPv4 and DHCPv6 - statefull SNAT
            Ecvd lan0- Default zone and Red segment
            Ecvd Wan0- wan0:1 ipv6 address MPLS2  - static IP
        5.Configure ECVA and ECVB as Hub appliances
        6.Configure IPSLA monitor rule to keep hairpin flow stick to ECVA as flow flaps between both hub flow verification is inconsitant.
        7.Configure overlay with hub and spoke topology and apply on all appliances
        8.update IPSLA dns address with IPv6 addresses
        9.Verify ipv6 Tunnel up count on ECVA and ecvc , count should be 5 except passthrough
        10.configure Edge HA on both GMS and Appliance deployment page- (know issue- only through GMS wont push lan1 config to appliances))
        11.Verify HA underlay tunnels with <redacted-ip> address are created with vlan's
        12.Update segmentation DNAT rules for both ipv6 and ipv4 and Firewall zone security policies.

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

    def test_00_ipv6_segmentation_hub_and_spoke_ha_setup(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.eca_dep_data,self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.ecc_dep_data, self.sps[2])
        self.step.genStep("Add interface labels")
        self.add_gms_interface_label()
        self.step.genStep("Add segments")
        self.add_segments()
        self.step.genStep("Enable subnet sharing for all segments")
        self.enableSubnetSharing_vrf(self.sps)
        self.step.genStep("Add Zones")
        self.add_zones(self.drive_data['all_zones'])
        self.step.genStep("Update deployment page of all appliances with lan and wan labels and segmentation")
        self.update_deployment(self.sps[0],interface=self.lan_interface[1],segment=self.segments[0],zone=self.zone[1],label=self.lan2_label,sub_label=self.lan2_label)
        self.update_deployment(self.sps[0], interface=self.lan_interface[0], segment="Default", zone=self.zone[0], label=self.lan0_label, sub_label=self.lan0_label)
        self.update_deployment(self.sps[0], interface=self.wan_interface[0], label="",sub_label=self.wan0_sub_label)
        self.update_deployment(self.sps[0], interface=self.wan_interface[1], label=self.wan1_label,sub_label=self.wan1_sub_label)
        self.update_deployment(self.sps[2], interface=self.lan_interface[1], segment=self.segments[0],zone=self.zone[1], label=self.lan2_label,sub_label=self.lan2_label)
        self.update_deployment(self.sps[2], interface=self.lan_interface[0], segment="Default", zone=self.zone[0],label=self.lan0_label, sub_label=self.lan0_label)
        self.update_deployment(self.sps[2], interface=self.wan_interface[0], label="",sub_label=self.wan0_sub_label)
        self.update_deployment(self.sps[2], interface=self.wan_interface[1], label=self.wan1_label,sub_label=self.wan1_sub_label)
        self.update_deployment(self.sps[3], interface=self.lan_interface[0], segment=self.segments[1],zone="Default", label=self.lan0_label,sub_label=self.lan0_label)
        self.update_deployment(self.sps[3], interface=self.wan_interface[0], label="",sub_label=self.wan0_sub_label)
        self.step.genStep("config ECVB HA appliance interface lable as a backup lable for ECVA")
        self.update_deployment(self.sps[1], interface=self.wan_interface[0], label="",sub_label=self.wan0_label)
        self.update_deployment(self.sps[2], interface=self.wan_interface[2], label="", sub_label=self.wan0_label)
        self.step.genStep("Configure ecva and ecvb as hub")
        self.config_hub()
        self.step.genStep("Update ipsla vrrp monitor rule to keep consistant flow on ecva")
        self.update_ipsla_vrrp_monitor(self.sps[1])
        self.step.genStep("Add Overlay with ipv6 labels")
        self.addOverlays(name=self.overlay_name)
        overlay_id=self.get_overlay_id(self.overlay_name)
        self.gmsrest.addApplyOverlays(nepk=self.apply_nepks, overlayid=overlay_id)
        self.step.genStep("Update ipsla dns address for ipv6")
        self.update_ipsla_with_ipv6_dns()
        self.step.genStep("Verify tunnel status and count")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=5, loops=10, interval=15)
        self.verifyTunnelsUpCount([self.spsessions[2]], max_tun=5, loops=10, interval=15)
        self.step.genStep("Configure HA")
        self.config_HA()
        self.step.genStep("configure HA on appliance ecva dna ecvb deployment page")
        self.updateDeploymentHA_config(sps=self.sps[0],data=self.ecva_ha_data)
        self.updateDeploymentHA_config(sps=self.sps[1],data=self.ecvb_ha_data)
        time.sleep(100)
        ha_info=getGmsRestSession(GmsRestURL.HAGROUPS)
        self.step.genStep("Verify tunnel status and count")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=6, loops=10, interval=15)
        self.verifyTunnelsUpCount([self.spsessions[2]], max_tun=8, loops=10, interval=15)
        self.step.genStep("Add DNAT rules for all segments")
        df_seg_net=self.src_blu_seg_ips[0]
        blue_prefix = df_seg_net.split(("::"))[0] + (lab_credentials.get('ip6_0002') + "/64")
        self.step.genStep("config Dnat rules fo red,blue and default segments")
        self.addIntersegment_DNAT(src_segment="Default", dst_segment=self.segments[0], dst_ip=blue_prefix, trans_dst_ip="", acl="", priority="20000",enable=True)

        df_seg_net=self.dst_red_seg_ips[0]
        red_prefix = df_seg_net.split(("::"))[0] + (lab_credentials.get('ip6_0002') + "/64")
        self.step.genStep("config Dnat rules fo red,blue and default segments")

        self.addIntersegment_DNAT(src_segment="Default", dst_segment=self.segments[1], dst_ip=red_prefix, trans_dst_ip="", acl="", priority="20001",enable=True)
        self.addIntersegment_DNAT(src_segment=self.segments[1], dst_segment=self.segments[0], dst_ip=blue_prefix, trans_dst_ip="", acl="", priority="20000", enable=True)
        self.addIntersegment_DNAT(src_segment=self.segments[0], dst_segment=self.segments[1], dst_ip=red_prefix, trans_dst_ip="", acl="", priority="20001", enable=True)

        df_seg_net=self.dst_df_seg_ips[0]
        df_prefix = df_seg_net.split(("::"))[0] + (lab_credentials.get('ip6_0002') + "/64")
        self.addIntersegment_DNAT(src_segment=self.segments[0], dst_segment="Default", dst_ip=df_prefix, trans_dst_ip="", acl="", priority="20000", enable=True)

        # df_seg_net = self.dst_df_seg_ips[1]
        # net_prefix = ".".join(df_seg_net.split(".")[:3]) + ".0/24"
        # self.addIntersegment_DNAT(src_segment=self.segments[0], dst_segment="Default", dst_ip=net_prefix,
        #                           trans_dst_ip="", acl="", priority="20002", enable=True)
        # self.addIntersegment_DNAT(src_segment=self.segments[0], dst_segment="Default", dst_ip=net_prefix,
        #                           trans_dst_ip="", acl="", priority="20003", enable=True)

        df_seg_net = self.dst_blu_seg_ips[1]
        net_prefix = ".".join(df_seg_net.split(".")[:3]) + ".0/24"
        self.addIntersegment_DNAT(src_segment=self.segments[1], dst_segment=self.segments[0], dst_ip=net_prefix,
                                  trans_dst_ip="", acl="", priority="20004", enable=True)
        self.addIntersegment_DNAT(src_segment="Default", dst_segment=self.segments[0], dst_ip=net_prefix,
                                  trans_dst_ip="", acl="", priority="20005", enable=True)

        df_seg_net = self.dst_red_seg_ips[1]
        net_prefix = ".".join(df_seg_net.split(".")[:3]) + ".0/24"
        self.addIntersegment_DNAT(src_segment=self.segments[0], dst_segment=self.segments[1], dst_ip=net_prefix,
                                  trans_dst_ip="", acl="", priority="20002", enable=True)
        self.addIntersegment_DNAT(src_segment="Default", dst_segment=self.segments[1], dst_ip=net_prefix,
                                  trans_dst_ip="", acl="", priority="20003", enable=True)

        self.step.genStep("add firewall security policy rules to all segmentations")
        self.addSecurityPolicy_vrf_zone()
        self.step.genStep("add Defualt route in ecva for internet breakout traffic")
        cmd_list=[("subnet ::/0  segment "),(("subnet 0.0.0.0/0  segment "))]
        for cmd in cmd_list:
            self.spsessions[0].execute(cmd+self.segments[1])

        self.step.genStep("Add route in TGD for internet traffic")
        gw=self.tb_para["ECVD-LAN0"]
        self.tgs[5]["tgsess"].execute(f"ip route add <redacted-ip>/24 via {gw} dev eth1")
        gw=self.tb_para["ECVA-LAN2"]
        self.tgs[1]["tgsess"].execute(f"ip route add <redacted-ip>/24 via {gw} dev eth1")



    def addSecurityPolicy_vrf_zone(self, action="allow", acl="", priority='20000', logging="disable",
                                   logging_priority="0", rule='enable'):
        self.step.genStep("Fetching All vrf zone map id's")
        zone_data=getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
        seg_pairs=self.all_zone_combinations(zone_data)
        for seg,zone in seg_pairs.items():
            self.policy_data = {"data": {"map1": {}}, "options": {"merge": False, "templateApply": False}}
            for i in zone:
                from_to = str(i[0]) + "_" + str(i[1])
                self.policy_data["data"]["map1"][from_to] = {
                    "prio": {
                        priority: {
                            "match": {'acl': acl},
                            "misc": {'rule': rule, 'logging': logging, 'logging_priority': logging_priority},
                            "comment": "",
                            "gms_marked": True,
                            "set": {'action': action}
                        },
                        "65535": {
                            "match": {},
                            "misc": {'rule': 'enable', 'logging': 'disable', 'logging_priority': 0},
                            "comment": "",
                            "gms_marked": True,
                            "set": {'action': 'deny'}
                        }
                    }
                }
            map = str(seg[0]) + "_" + str(seg[1])
            tail_url = GmsRestURL.VRF_SECURITY_POLICY_MAP % map
            postGmsRestSession(tail_url, self.policy_data)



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
                        j["label"]=str(self.wan0_label)
                    elif vlan==101 and sps["name"]==self.sp_names[1]:
                        j["label"]=str(self.wan0_sub_label)
                    elif vlan==102 and sps["name"]==self.sp_names[1]:
                        j["label"]=str(self.wan1_label)
                    elif vlan==103 and sps["name"]==self.sp_names[1]:
                        j["label"]=str(self.wan1_sub_label)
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

    def update_ipsla_vrrp_monitor(self,sps):
        data=applianceGetBySp(RestURL.IPSLA_CONFIG_MANAGERS, sps)
        ipsladata={
                    "operation": {
                      "OPR_vrrp-monitor_1138": {
                        "type": "vrrp-monitor",
                        "port-name": "lan1"
                      }
                    },
                    "upAction": "def-subnet",
                    "downAction": {
                      "DN_ACTION_subnet-metric_1139": {
                        "type": "subnet-metric",
                        "delta": "10"
                      }
                    },
                    "enable": True,
                    "comment": "",
                    "interval": "30",
                    "routeLabelId": 0,
                    "gms_marked": False
                  }
        data["MGR_vrrp-monitor_1137"]=ipsladata
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, data, sps)
    

    def tearDown(self):
        clearAllVRInfo(self.vrs)
        clearAllTgInfos(self.tgs)
        for ses in self.spsessions:
            ses.execute('active-flows reset-all')
            ses.close()

