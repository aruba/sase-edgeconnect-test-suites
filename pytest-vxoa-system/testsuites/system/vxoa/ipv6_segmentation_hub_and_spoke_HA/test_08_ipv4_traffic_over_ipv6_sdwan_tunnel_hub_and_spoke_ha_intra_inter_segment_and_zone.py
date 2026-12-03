from unittest import TestCase
import pytest
import os,sys
from api.common.temp_dependency import *
from api.common.apmgm_dependency import *
from api.common.vrcli import *

pytestmark = [pytest.mark.ipv6_segmentation_dualstack,pytest.mark.test_08_ipv4_trffic_over_ipv6_sdwan_tunnel_hub_and_spoke_ha_intra_inter_segment_and_zone]

class test08ipv6segmentationipv4tunnelhubandspokehaintrasegmentandzone(SystemVxoaIpv6SegmentationEdgeHaDualStack,TestCase):
    """
    Ipv6 Segmentation
    Description:Verify different segments and zone with hub and spoke and edge HA with ipv4 Traffic
    Supported Version: <redacted-ip>+
    Category/group:routing
    Feature:ipv6 segmentation
    author: shankar

    steps:
        1. Verify ipv4 traffic with inter RED and Blue segment and inter Lan and default zone with hairpin at ECVA and
         traffic between spokes src ECVD- TGD and dst ECVC-TGC3
        2. Verify ipv4 traffic with intra BLUE segments and inter lan to lan zone with traffic between spokes dst TGA3- ECVA and src TGC3-ECVC
        3. Verify ipv4 traffic with Default segment to non default and inter zone with hairpin at ECVA and traffic between spokes dst TGD-ECVD and src TGC2 ECVC
        4. Verify ipv4 traffic with Default segments and inter zone with src TGA1- ECVA and dst ECVC TGC2.
        5. Verify ipv4 internet traffic with Default segments and inter zone with TGC2- ECVC and  wan interface with dhcp.
        6. Verify ipv4 internet traffic with Red segments and intra zone with TGD- ECVD and  Hairping in ECVA.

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
        self.ip_type = 'ipv4'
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


    def test_08_ipv4_via_ipv6_tunnel_HA_hub_and_spoke_ha_inter_segment_and_zone_with_hairpin(self):
        self.step.genInfo("Verify ipv4 traffic with inter RED and Blue segment and inter Lan and default zone with hairpin at ECVA and traffic between spokes src ECVD- TGD and dst ECVC-TGC3")
        self.tg_client = self.tgs[4]
        self.sendTraffic(tg_client=self.tg_client,dst_ip=self.dst_red_seg_ips[1])
        time.sleep(2)
        flow=self.GetFlowWithVrfId1(netpk=self.nepks[0],src=self.src_blu_seg_ips[1],dst=self.dst_red_seg_ips[1],protocol="icmp",uptime="anytime")
        logger.info(flow)
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Segments"] if "Source Segment" in x]
        self.step.genInfo(f'Expected:{self.segments[0]} Actual:{match_flow[0]["Source Segment"]}')
        assert_true(self.segments[0] in match_flow[0]["Source Segment"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Segments"] if "Dest Segment" in x]
        self.step.genInfo(f'Expected:{self.segments[1]} Actual:{match_flow[0]["Dest Segment"]}')
        assert_true(self.segments[1] in match_flow[0]["Dest Segment"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Route"] if "LAN routing" in x]
        self.step.genInfo(f'Expected:HAIRPIN1 Actual:{match_flow[0]["LAN routing"]}')
        assert_true("HAIRPIN1" in match_flow[0]["LAN routing"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Route"] if "Overlay" in x]
        self.step.genInfo(f'Expected:{self.overlay_name} Actual:{match_flow[0]["Overlay"]}')
        assert_true(self.overlay_name in match_flow[0]["Overlay"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Security"] if "Flow Source Zone" in x]
        self.step.genInfo(f'Expected:{self.all_zones[1]} Actual:{match_flow[0]["Flow Source Zone"]}')
        assert_true(self.all_zones[1] in match_flow[0]["Flow Source Zone"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Security"] if "Flow Dest Zone" in x]
        self.step.genInfo(f'Expected:{"Default"} Actual:{match_flow[0]["Flow Dest Zone"]}')
        assert_true('Default' in match_flow[0]["Flow Dest Zone"])

    def test_09_ipv4_via_ipv6_tunnel_HA_hub_and_spoke_intra_segment_and_zone_with_hairpin(self):
        self.step.genInfo("Verify ipv4 traffic with intra BLUE segments and inter lan to lan zone with traffic between spokes dst TGA3- ECVA and src TGC3-ECVC")
        self.tg_client = self.tgs[4]
        self.sendTraffic(tg_client=self.tg_client,dst_ip=self.dst_blu_seg_ips[1])
        time.sleep(2)
        flow=self.GetFlowWithVrfId1(netpk=self.nepks[0],src=self.src_blu_seg_ips[1],dst=self.dst_blu_seg_ips[1],protocol="icmp",uptime="anytime")
        logger.info(flow)
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Segments"] if "Source Segment" in x]
        self.step.genInfo(f'Expected:{self.segments[0]} Actual:{match_flow[0]["Source Segment"]}')
        assert_true(self.segments[0] in match_flow[0]["Source Segment"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Segments"] if "Dest Segment" in x]
        self.step.genInfo(f'Expected:{self.segments[0]} Actual:{match_flow[0]["Dest Segment"]}')
        assert_true(self.segments[0] in match_flow[0]["Dest Segment"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Route"] if "Overlay" in x]
        self.step.genInfo(f'Expected:{self.overlay_name} Actual:{match_flow[0]["Overlay"]}')
        assert_true(self.overlay_name in match_flow[0]["Overlay"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Security"] if "Flow Source Zone" in x]
        self.step.genInfo(f'Expected:{self.all_zones[1]} Actual:{match_flow[0]["Flow Source Zone"]}')
        assert_true(self.all_zones[1] in match_flow[0]["Flow Source Zone"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Security"] if "Flow Dest Zone" in x]
        self.step.genInfo(f'Expected:{self.all_zones[1]} Actual:{match_flow[0]["Flow Dest Zone"]}')
        assert_true(self.all_zones[1] in match_flow[0]["Flow Dest Zone"])



    def test_10_ipv4_via_ipv6_tunnel_HA_hub_and_spoke_default_to_nondefault_segment_and_zone_with_hairpin(self):
        self.step.genInfo("Verify ipv4 traffic with Default segment to non default and inter zone with hairpin at ECVA and traffic between spokes dst TGD-ECVD and src TGC2 ECVC")
        self.tg_client = self.tgs[3]
        self.sendTraffic(tg_client=self.tg_client,dst_ip=self.dst_red_seg_ips[1])
        time.sleep(2)
        flow=self.GetFlowWithVrfId1(netpk=self.nepks[0],src=self.src_df_seg_ips[1],dst=self.dst_red_seg_ips[1],protocol="icmp",uptime="anytime")
        logger.info(flow)
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Segments"] if "Source Segment" in x]
        self.step.genInfo(f'Expected:{"Default"} Actual:{match_flow[0]["Source Segment"]}')
        assert_true("Default" in match_flow[0]["Source Segment"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Segments"] if "Dest Segment" in x]
        self.step.genInfo(f'Expected:{self.segments[1]} Actual:{match_flow[0]["Dest Segment"]}')
        assert_true(self.segments[1] in match_flow[0]["Dest Segment"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Route"] if "LAN routing" in x]
        self.step.genInfo(f'Expected:HAIRPIN1 Actual:{match_flow[0]["LAN routing"]}')
        assert_true("HAIRPIN1" in match_flow[0]["LAN routing"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Route"] if "Overlay" in x]
        self.step.genInfo(f'Expected:{self.overlay_name} Actual:{match_flow[0]["Overlay"]}')
        assert_true(self.overlay_name in match_flow[0]["Overlay"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Security"] if "Flow Source Zone" in x]
        self.step.genInfo(f'Expected:{self.all_zones[0]} Actual:{match_flow[0]["Flow Source Zone"]}')
        assert_true(self.all_zones[0] in match_flow[0]["Flow Source Zone"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Security"] if "Flow Dest Zone" in x]
        self.step.genInfo(f'Expected:{"Default"} Actual:{match_flow[0]["Flow Dest Zone"]}')
        assert_true('Default' in match_flow[0]["Flow Dest Zone"])

    def test_11_ipv4_via_ipv6_tunnel_HA_default_to_default_segment_and_non_default_zone(self):
        logger.info("send ipv4 traffic from Default to `Default` segment with non default lan0 zone to lan0 intra zone tgc2 to tgb1")
        self.tg_client = self.tgs[3]
        dst_ip=self.tb_para["TGB1-ETH1"]
        self.sendTraffic(tg_client=self.tg_client,dst_ip=dst_ip)
        time.sleep(2)
        flow=self.GetFlowWithVrfId1(netpk=self.nepks[1],src=self.src_df_seg_ips[1],dst=dst_ip,protocol="icmp",uptime="anytime")
        logger.info(flow)
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Segments"] if "Source Segment" in x]
        self.step.genInfo(f'Expected:{"Default"} Actual:{match_flow[0]["Source Segment"]}')
        assert_true("Default" in match_flow[0]["Source Segment"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Segments"] if "Dest Segment" in x]
        self.step.genInfo(f'Expected:{"Default"} Actual:{match_flow[0]["Dest Segment"]}')
        assert_true("Default" in match_flow[0]["Dest Segment"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Route"] if "Overlay" in x]
        self.step.genInfo(f'Expected:{self.overlay_name} Actual:{match_flow[0]["Overlay"]}')
        assert_true(self.overlay_name in match_flow[0]["Overlay"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Security"] if "Flow Source Zone" in x]
        self.step.genInfo(f'Expected:{self.all_zones[0]} Actual:{match_flow[0]["Flow Source Zone"]}')
        assert_true(self.all_zones[0] in match_flow[0]["Flow Source Zone"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Security"] if "Flow Dest Zone" in x]
        self.step.genInfo(f'Expected:{"Default"} Actual:{match_flow[0]["Flow Dest Zone"]}')
        assert_true("Default" in match_flow[0]["Flow Dest Zone"])

    def test_12_ipv6_segmentation_HA_non_default_to_ipv4_inet_breakout_with_ipv6_dhcp_on_wan(self):
        self.step.genInfo("Verify ipv4 internet traffic with non Default segments and inter zone with TGA3- ECVA and  wan interface with dhcp")
        self.tg_client =  self.tgs[1]
        self.sendTraffic(tg_client=self.tg_client,dst_ip=self.google_ip[1])
        time.sleep(2)
        flow=self.GetFlowWithVrfId1(netpk=self.nepks[0],src=self.dst_blu_seg_ips[1],dst=self.google_ip[1],protocol="icmp",uptime="anytime")
        logger.info(flow)
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Segments"] if "Source Segment" in x]
        self.step.genInfo(f'Expected:{self.segments[0]} Actual:{match_flow[0]["Source Segment"]}')
        assert_true(self.segments[0] in match_flow[0]["Source Segment"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Segments"] if "Dest Segment" in x]
        self.step.genInfo(f'Expected:{"Default"} Actual:{match_flow[0]["Dest Segment"]}')
        assert_true("Default" in match_flow[0]["Dest Segment"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Route"] if "WAN routing" in x]
        self.step.genInfo(f'Expected:Passthrough Actual:{match_flow[0]["WAN routing"]}')
        assert_true("Passthrough" and "wan1" in match_flow[0]["WAN routing"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Route"] if "Overlay" in x]
        self.step.genInfo(f'Expected:{self.overlay_name} Actual:{match_flow[0]["Overlay"]}')
        assert_true(self.overlay_name in match_flow[0]["Overlay"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Security"] if "Flow Source Zone" in x]
        self.step.genInfo(f'Expected:{self.all_zones[1]} Actual:{match_flow[0]["Flow Source Zone"]}')
        assert_true(self.all_zones[1] in match_flow[0]["Flow Source Zone"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Security"] if "Flow Dest Zone" in x]
        self.step.genInfo(f'Expected:{"Default"} Actual:{match_flow[0]["Flow Dest Zone"]}')
        assert_true('Default' in match_flow[0]["Flow Dest Zone"])

    def test_13_ipv6_segmentation_HA_verify_Hub_ipv4_hairpin_with_internet_traffic_and_intra_zone(self):
        self.step.genInfo("Verify ipv4 internet hairpin traffic with Red segments and intra zone with TGD- ECVD and  Hairping in ECVA.")
        self.tg_client = self.tgs[5]
        self.sendTraffic(tg_client=self.tg_client,dst_ip=self.google_ip[1])
        time.sleep(2)
        flow=self.GetFlowWithVrfId1(netpk=self.nepks[0],src=self.dst_red_seg_ips[1],dst=self.google_ip[1],protocol="icmp",uptime="anytime")
        logger.info(flow)
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Segments"] if "Source Segment" in x]
        self.step.genInfo(f'Expected:{self.segments[1]} Actual:{match_flow[0]["Source Segment"]}')
        assert_true(self.segments[1] in match_flow[0]["Source Segment"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Segments"] if "Dest Segment" in x]
        self.step.genInfo(f'Expected:{"Default"} Actual:{match_flow[0]["Dest Segment"]}')
        assert_true("Default" in match_flow[0]["Dest Segment"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Route"] if "LAN routing" in x]
        self.step.genInfo(f'Expected:HAIRPIN1 Actual:{match_flow[0]["LAN routing"]}')
        assert_true("HAIRPIN1" in match_flow[0]["LAN routing"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Route"] if "Overlay" in x]
        self.step.genInfo(f'Expected:{self.overlay_name} Actual:{match_flow[0]["Overlay"]}')
        assert_true(self.overlay_name in match_flow[0]["Overlay"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Security"] if "Flow Source Zone" in x]
        self.step.genInfo(f'Expected:{"Default"} Actual:{match_flow[0]["Flow Source Zone"]}')
        assert_true("Default" in match_flow[0]["Flow Source Zone"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Security"] if "Flow Dest Zone" in x]
        self.step.genInfo(f'Expected:{"Default"} Actual:{match_flow[0]["Flow Dest Zone"]}')
        assert_true('Default' in match_flow[0]["Flow Dest Zone"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Route"] if "Map Name" in x]
        self.step.genInfo(f'Expected:{"Built-in Policy"} Actual:{match_flow[0]["Map Name"]}')
        assert_true('Built-in Policy' in match_flow[0]["Map Name"])


    def test_14_ipv6_segmentation_HA_verify_ipv4_hairpin_traffic_via_HA_secondary_appliance(self):
        self.delete_ipsla_vrrp_monitor(self.sps[1])
        self.update_ipsla_vrrp_monitor(self.sps[0])
        self.step.genInfo("Verify ipv4 hairpin traffic in HA secondary device ECVB from src tgc2 and dst tgd")
        self.spsessions[2].execute("interface wan0 shutdown")
        self.spsessions[2].execute("interface wan1 shutdown")
        time.sleep(120)
        self.tg_client = self.tgs[3]
        self.sendTraffic(tg_client=self.tg_client,dst_ip=self.dst_red_seg_ips[1])
        time.sleep(2)
        flow=self.GetFlowWithVrfId1(netpk=self.nepks[1],src=self.src_df_seg_ips[1],dst=self.dst_red_seg_ips[1],protocol="icmp",uptime="anytime")
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Segments"] if "Source Segment" in x]
        self.step.genInfo(f'Expected:{"Default"} Actual:{match_flow[0]["Source Segment"]}')
        assert_true("Default" in match_flow[0]["Source Segment"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Segments"] if "Dest Segment" in x]
        self.step.genInfo(f'Expected:{self.segments[1]} Actual:{match_flow[0]["Dest Segment"]}')
        assert_true(self.segments[1] in match_flow[0]["Dest Segment"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Route"] if "LAN routing" in x]
        self.step.genInfo(f'Expected:HAIRPIN1 Actual:{match_flow[0]["LAN routing"]}')
        assert_true("HAIRPIN1" in match_flow[0]["LAN routing"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Route"] if "Overlay" in x]
        self.step.genInfo(f'Expected:{self.overlay_name} Actual:{match_flow[0]["Overlay"]}')
        assert_true(self.overlay_name in match_flow[0]["Overlay"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Security"] if "Flow Source Zone" in x]
        self.step.genInfo(f'Expected:{self.all_zones[0]} Actual:{match_flow[0]["Flow Source Zone"]}')
        assert_true(self.all_zones[0] in match_flow[0]["Flow Source Zone"])
        match_flow = [x for x in [x for x in flow if "General" in x][0]["General"]["Security"] if "Flow Dest Zone" in x]
        self.step.genInfo(f'Expected:{"Default"} Actual:{match_flow[0]["Flow Dest Zone"]}')
        assert_true('Default' in match_flow[0]["Flow Dest Zone"])
        self.spsessions[2].execute("no interface wan0 shutdown")
        self.spsessions[2].execute("no interface wan1 shutdown")
        self.delete_ipsla_vrrp_monitor(self.sps[0])
        self.update_ipsla_vrrp_monitor(self.sps[1])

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


