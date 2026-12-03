from unittest import TestCase

import pytest
import os,sys
import ipaddress
from api.common.temp_dependency import *
from api.common.apmgm_dependency import *
from api.common.vrcli import *


pytestmark = [pytest.mark.ipv6_segmentation_mrss_routing,pytest.mark.test_01_ipv6_segmentation_mrss_hub_and_spoke_verify_routing_peers_and_static_route_sharing]

class test01ipv6segmentationmrsshubandspokeverifyroutingpeersandstaticroutesharing(SystemVxoaIpv6SegmentationMrssTemp,TestCase):
    """
    Ipv6 Segmentation mrss
    Description:Verify routing peers on hub and spoke in multi region routing with ipv6 segmentation and verify static routes sharng between regions.
    Supported Version: <redacted-ip>+
    Category/group:routing
    Feature:ipv6 segmentation
    author: shankar

    steps:
        1. Verify tunnels are created between RegionA HA HUB1 ECVA and ECVB to RegionA spoke ECVF.
        2. Verify tunnels are created between RegionB HUB2 ECVD to RegionA HA HUB1 ECVA and ECVB and RegionB spoke ECVE.
        3.Add static routes on all spokes and hubs in both regions and verify routes are shared between spokes and hubs in same region and also between regions based on the metric.
        4.Change metric of static route on spoke2 ECVD and verify the change is reflected
        5. Verify ipv4 internet breakout with hairpin at ECVA and traffic from spoke2 ECVD to google and verify the traffic goes out via correct segment and zone with correct overlay and routing.
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.components = ApMgmGlobals.getTestbed().testbed["components"]
        self.tb_para = ApMgmGlobals.getTestbed().testbed["parameters"]
        self.tg_names = ["SQA-AUTO23-TGA1", "SQA-AUTO23-TGA3", "SQA-AUTO23-TGB1", "SQA-AUTO23-TGC2", "SQA-AUTO23-TGC3",
                         "SQA-AUTO23-TGD1"]
        self.sp_names = ["SQA-AUTO23-ECVA", "SQA-AUTO23-ECVB", "SQA-AUTO23-ECVC", "SQA-AUTO23-ECVD", "SQA-AUTO23-ECVF",
                         "SQA-AUTO23-ECVE"]
        self.vr_names = ["SQA-AUTO23-VR1", "SQA-AUTO23-VR2"]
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
        self.static_routes = self.drive_data['static_routes']
        self.ipv6_static_routes = self.drive_data['ipv6_static_routes']
        self.c3_spoke2_ip = [self.static_routes[-1]]
        self.c3_spoke2_ipv6= [self.ipv6_static_routes[-1]]
        self.exp_routing_peers = [[self.sp_names[3], self.sp_names[4]],
                                  [self.sp_names[3], self.sp_names[4]],
                                  [self.sp_names[3]],
                                  [self.sp_names[0], self.sp_names[1], self.sp_names[2], self.sp_names[5]],
                                  [self.sp_names[1], self.sp_names[0]],
                                  [self.sp_names[3]]]
        self.static_ipv4_subnet=self.formatRoutes(self.static_routes,ip_version='ipv4')
        self.static_ipv6_subnet=self.formatRoutes(self.ipv6_static_routes,ip_version='ipv6')

    def test_01_ipv6_segmentation_mrss_hub_and_spoke_verify_routing_peers(self):
        self.step.genInfo("Verify ipv6 traffic with inter RED and Blue segment and inter Lan and default zone with hairpin at ECVA and traffic between spokes src ECVD- TGD and dst ECVC-TGC3")
        self.verifyRoutingPeers()
        self.addStaticRoutes(ip_version='ipv4',static_routes=self.static_routes)
        self.addStaticRoutes(ip_version='ipv6', static_routes=self.ipv6_static_routes)

    def test_01a_ipv6_segmentation_mrss_hub_and_spoke_verify_routing_peers_and_static_route_sharing(self):
        self.step.genStep("Verify RegionA HA HUB's ECVA and ECVB learned ipv4 static routes are shared with Spoke ECVF in same region via HUB1 ecvd")
        self.verifyRoutes(self.nepks[4], [self.static_ipv4_subnet[2]],
                          [[{'metric': 150, 'peername': self.sp_names[0]}],
                           [{'metric': 160, 'peername': self.sp_names[1]}]], num=2)
        self.step.genStep("Verify RegionA HA HUB's ECVA and ECVB learned routes ipv6 static routes are shared with Spoke ECVF in same region via HUB1 ecvd")
        self.verifyRoutes(self.nepks[4], [self.static_ipv6_subnet[2]],
                          [[{'metric': 150, 'peername': self.sp_names[0]}],
                           [{'metric': 160, 'peername': self.sp_names[1]}]], num=2)

        self.step.genStep("Verify RegionA HA HUB 1 ECVA ipv4 static routes are shared with Spoke ECVF in same region")
        self.verifyRoutes(self.nepks[4], [self.static_ipv4_subnet[0]],
                          [[{'metric': 50, 'peername': self.sp_names[0]}]])

        self.step.genStep("Verify RegionA HA HUB 1 ECVA ipv6 static routes are shared with Spoke ECVF in same region")
        self.verifyRoutes(self.nepks[4], [self.static_ipv6_subnet[0]],
                          [[{'metric': 50, 'peername': self.sp_names[0]}]])

        self.step.genStep("Verify RegionA spoke ECVF ipv4 static routes are shared with ECVA hub in same region")
        self.verifyRoutes(self.nepks[0], [self.static_ipv4_subnet[4]],
                          [[{'metric': 50, 'peername': self.sp_names[4]}]])

        self.step.genStep("Verify RegionA spoke ECVF ipv6 static routes are shared with ECVA hub in same region")
        self.verifyRoutes(self.nepks[0], [self.static_ipv6_subnet[4]],
                          [[{'metric': 50, 'peername': self.sp_names[4]}]])

        self.step.genStep("Verify RegionB HUB2 ECVD ipv4 static routes are shared with RegionA HA HUB1 ECVB")
        self.verifyRoutes(self.nepks[1], [self.static_ipv4_subnet[3]],
                          [[{'metric': 50, 'peername': self.sp_names[3]}]])

        self.step.genStep("Verify RegionB HUB2 ECVD ipv6 static routes are shared with RegionA HA HUB1 ECVB")
        self.verifyRoutes(self.nepks[1], [self.static_ipv6_subnet[3]],
                          [[{'metric': 50, 'peername': self.sp_names[3]}]])

        self.step.genStep("Verify RegionB spoke ECVC ipv4 static routes are shared with RegionA HA HUB1 ECVB via HUB ECVD")
        self.verifyRoutes(self.nepks[1], [self.static_ipv6_subnet[2]],
                          [[{'metric': 100, 'peername': self.sp_names[3]}]])

        self.step.genStep("Verify RegionB spoke ECVC ipv6 static routes are shared with RegionA HA HUB1 ECVB via HUB ECVD")
        self.verifyRoutes(self.nepks[1], [self.static_ipv6_subnet[2]],
                          [[{'metric': 100, 'peername': self.sp_names[3]}]])

        self.step.genStep("Verify RegionB spoke ECVC ipv6 static routes are not shared with RegionA HA HUB1 via ECVC")
        try:
            self.verifyRoutes(self.nepks[1], [self.static_ipv6_subnet[2]],
                              [[{'metric': 100, 'peername': self.sp_names[2]}]])
            # If no exception was raised, the route exists (which is unexpected), so fail the test
            assert False, f"Route unexpectedly found via {self.sp_names[2]}"
        except AssertionError as e:
            # If assertion error contains the expected peername (ECVD), it means route is via correct peer
            if self.sp_names[3] in str(e):  # SQA-AUTO23-ECVD
                pass  # This is expected behavior
            else:
                raise  # Re-raise if it's a different assertion error


    def test_01b_ipv6_segmentation_mrss_hub_and_spoke_verify_static_route_after_metric_change(self):
        self.config_Local_Route_On_SP(sp=self.sps[5], subnet=self.c3_spoke2_ip, vrf="Default",metric='75',zone="Default")
        time.sleep(30)
        self.step.genStep("Verify RegionA HA HUB's ECVA and ECVB learned static routes has updated metric from Spoke ECVE in RegionB")
        self.verifyRoutes(self.nepks[4], [self.static_ipv4_subnet[5]],
                          [[{'metric': 175, 'peername': self.sp_names[0]}],
                           [{'metric': 185, 'peername': self.sp_names[1]}]], num=2)


    def test_01c_ipv6_segmentation_mrss_hub_and_spoke_verify_inet_breakout_via_different_region(self):
        self.step.genInfo("Verify ipv4 internet hairpin traffic with Red segments and intra zone with TGD- ECVD and  Hairping in RegionA ECVA.")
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

    def get_seg_zone_id(self,seg_name = "Default",zone_name = "Default"):
        self.step.genStep('Get Zone id which is derived from zone name and segments name')
        seg_zone_maps= getGmsRestSession(GmsRestURL.VRF_SEGMENT_ZONES_MAP)
        for vrf_zone in seg_zone_maps:
            if vrf_zone['zoneName'] == zone_name and vrf_zone['vrfName'] == seg_name:
                zoneId =  vrf_zone['zoneId']
                vrfId = vrf_zone['vrfId']
                break
        return [vrfId,zoneId]


    def config_Local_Route_On_SP(self,sp,subnet,vrf,intf='default',next_hop=('0.0.0.0'),metric="50",comment='',subnet_mask='24',zone='',vxlan=False,add=True):
        self.step.genStep("Add/Update Local or static route on SP on vrf %s"%vrf)
        if zone == '':
            zone = self.zone_name
        [vrfId, zoneId] = self.get_seg_zone_id(vrf, zone)
        subnets_configured = applianceGetBySp(RestURL.VRF_SUBNETS3_CONFIGURED %vrfId,sp)
        # Handle if subnet is passed as a list
        if isinstance(subnet, list):
            subnet = subnet[0]
        prefix = f"{subnet}"
        subnet = str(ipaddress.ip_network(prefix, strict=False))
        add_route = {
            "prefix": {
                subnet: {
                    "nhop":{
                        next_hop: {
                            "interface": {
                                intf: {
                                    "metric":int(metric),
                                    "zone_id":int(zoneId),
                                    "vxlan":vxlan
                                }
                            }
                        }
                    }
                }
            }
        }
        if add:
            subnets_configured.update(add_route)
        else:
            if subnets_configured != {}:
                subnets_configured['prefix'].pop(subnet,None)

        appliancePostBySp(RestURL.VRF_SUBNETS3_CONFIGURED % vrfId,subnets_configured, sp)
        time.sleep(10)

    def tearDown(self):
            clearAllTgInfos(self.tgs)
            clearAllVRInfo(self.vrs)
            for ses in self.spsessions:
                ses.execute('active-flows reset-all')
                ses.close()


