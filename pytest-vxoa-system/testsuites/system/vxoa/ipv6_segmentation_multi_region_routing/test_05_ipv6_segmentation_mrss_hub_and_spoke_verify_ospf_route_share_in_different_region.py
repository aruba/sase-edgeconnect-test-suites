from unittest import TestCase

import pytest
import os,sys
import lab_credentials
from api.common.temp_dependency import *
from api.common.apmgm_dependency import *
from api.common.vrcli import *


pytestmark = [pytest.mark.ipv6_segmentation_mrss_routing,pytest.mark.test_05_ipv6_segmentation_mrss_hub_and_spoke_verify_ospf_route_share_in_different_region]

class test05ipv6segmentationmrsshubandspokeverifyospfrouteshareindifferentregion(SystemVxoaIpv6SegmentationMrssTemp,TestCase):
    """
    Ipv6 Segmentation Mrss
    Description:Verify ospf routes are shared between hub and spoke in different region with multi region routing.
    Supported Version: <redacted-ip>+
    Category/group:routing
    Feature:ipv6 segmentation
    author: shankar

    steps:
        1. Update route redistribution maps for ospf, subnet share, bgp_inbound and bgp_outbound
        2. Configure OSPF on VR2 in RegionA
        3. Configure ospf on appliance ECVF
        4. Verify RegionA ospf routes are shared with HUB in  RegionA
        5. Verify RegionA ospf routes are shared with HUB ECVD in  RegionB
        6. Verify RegionA ospf routes are shared with spoke ECVE in  RegionB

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
        self.ip_type = 'ipv6'
        self.ospf_ip=[self.tb_para["VR2-GIGABITETHERNET1"],self.tb_para["TGF1-ETH1"]]
        self.ospf_subnet = self.formatRoutes(self.ospf_ip, ip_version='ipv4')

    def test_05_ipv6_segmentation_mrss_hub_and_spoke_verify_ospf_route_share_in_different_region(self):
        self.step.genStep("Update route redistribution maps for ospf, subnet share, bgp_inbound and bgp_outbound")
        self.update_default_rtmap(self.sps[5])
        self.update_default_rtmap(self.sps[4])
        self.step.genStep("Configure OSPF on VR2 in RegionA")
        self.config_vr_ospf(self.vrs[1])
        self.step.genStep("Configure ospf on appliance ECVF")
        self.configOspf(self.sps[4])
        self.addOspfInterface(self.sps[4],"lan0",admin_status=True)
        self.UpdateInterfaceStatus(self.sps[4], status=True, interface_name="lan0")
        time.sleep(60)
        assert_true(self.getOspfNeighborsState(self.sps[4], neighbors=[self.tb_para["VR2-GIGABITETHERNET1"]]), 'Full')

        self.step.genStep("Verify RegionA ospf routes are shared with HUB in  RegionA")
        self.verifyRoutes(self.nepks[0], [self.ospf_subnet[1]],
                          [[{'metric': 2, 'peername': self.sp_names[4]}]])
        self.verifyRoutes(self.nepks[1], [self.ospf_subnet[1]],
                          [[{'metric': 2, 'peername': self.sp_names[4]}]])
        self.step.genStep("Verify RegionA ospf routes are shared with HUB ECVD in  RegionB")
        self.verifyRoutes(self.nepks[3], [self.ospf_subnet[1]],
                          [[{'metric': 52, 'peername': self.sp_names[0]}],[{'metric': 62, 'peername': self.sp_names[1]}]],num=2)

        self.step.genStep("Verify RegionA ospf routes are shared with spoke ECVE in  RegionB")
        self.verifyRoutes(self.nepks[5], [self.ospf_subnet[1]],
                          [[{'metric': 102, 'peername': self.sp_names[3]}]])



    def config_vr_ospf(self, vr):
        nb_1 = ".".join(self.ospf_ip[0].split(".")[:3]) + ".0"
        nb_2 = ".".join(self.ospf_ip[1].split(".")[:3]) + ".0"
        self.clear_buffer(vr["vr_sess"])
        vr["vr_sess"].execute("config terminal\n")
        self.step.genStep("adding configuration in %s" % vr["name"])
        vr["vr_sess"].execute(f"router ospf 1\n")
        vr["vr_sess"].execute(f'network {nb_1} 0.0.0.255 area 0\n')
        vr["vr_sess"].execute(f'network {nb_2} 0.0.0.255 area 0\n')
        vr["vr_sess"].execute(f"exit\n")
        vr["vr_sess"].execute(f'interface GigabitEthernet 1\n')
        vr["vr_sess"].execute(f"ip ospf authentication\n")
        vr["vr_sess"].execute("ip ospf authentication-key %s\n" % lab_credentials.get('ospf_auth_key'))
        vr["vr_sess"].execute("exit\n")
        out = vr["vr_sess"].execute("commit\n")
        time.sleep(4)
        if "Commit failed" in out:
            vr["vr_sess"].execute("exit discard\n")
        else:
            vr["vr_sess"].execute("save\n")
            time.sleep(2)
            vr["vr_sess"].execute("exit\n")

    def update_default_rtmap(self,appliance):
        "update reoute redistrubution maps of subnet share,bgp_inbound and bgp_outbound"
        subshare_out_maps = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, appliance)
        subshare_out_maps["default_rtmap_to_subsh"]["prio"]["65525"]["set"]["action"]="permit"
        subshare_out_maps["default_rtmap_to_subsh"]["prio"]["65535"]["set"]["action"] = "permit"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, subshare_out_maps, appliance)

        # update bgp inbound redistribution
        bgp_inbound=applianceGetBySp(RestURL.ROUTE_REDIST_MAP_BGP_IN,appliance)
        bgp_inbound["default_rtmap_bgp_inbound_br"]["prio"]["65535"]["set"]["action"] = "permit"
        bgp_inbound["default_rtmap_bgp_inbound_pe"]["prio"]["65535"]["set"]["action"] = "permit"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_BGP_IN, bgp_inbound,appliance)

    def configOspf(self, sp, segment='Default', redist_map='default_rtmap_to_ospf', rtr_id=(lab_credentials.get('ip_0381')), opaque_enable=False):
        self.step.genStep('Configure OSPF on the %s segment on the appliance %s.' % (segment, sp['name']))
        rest_data = {"redistMapToOSPF": redist_map, "enable": True, "routerId": rtr_id, "opaque_enable": opaque_enable}
        segment_id = self.get_segment_id(segment)
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, rest_data, sp)
        self.step.genInfo("Configuring Area")
        area=('0.0.0.0')
        area_type=0
        self.step.genStep('Configure OSPF Area %s on the %s segment on the appliance %s' % (area, segment_id, sp['name']))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, sp)
        rest_data[str(segment_id)][area] = {"area_type": area_type}
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, rest_data, sp)

    def addOspfInterface(self, sp, interface, segment='Default', cost=1, area=('0.0.0.0'),auth_type='Text',
                         priority=1, transmit_delay=1, retransmit_interval=4, hello_interval=10, dead_interval=40,admin_status=True):
        data = {
                "cost": cost,
                "area": area,
                "authType": auth_type,
                "authKey": lab_credentials.get('ospf_auth_key'),
                "priority": priority,
                "transmitDelay": transmit_delay,
                "retransmitInterval": retransmit_interval,
                "helloInterval": hello_interval,
                "deadInterval": dead_interval,
                "adminStatus": admin_status
              }
        self.step.genStep(f'Configure OSPF interface {interface} on the {segment} segment on the appliance {sp["name"]} when admin status is {admin_status}')
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, sp)
        rest_data[interface] = data
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, rest_data, sp)

    def UpdateInterfaceStatus(self,sp,status=None,segment='Default',interface_name=None):
        if interface_name is None:
            return
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, sp)
        rest_data[interface_name]['adminStatus'] = status
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, rest_data, sp)

    def getOspfNeighborsState(self, sp, segment='Default', neighbors=[]):
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_NEIGHBOR_STATE % segment_id, sp)
        neighbors_state = []
        if rest_data:
            self.step.genInfo('Get the neighbors "%s" state on the %s segment on the appliance %s.' % (neighbors, segment, sp['name']))
            peers = [x for x in rest_data['neighborState'] if x['ip_addr'] in neighbors]
            neighbors_state = [x['neighbor_state'] for x in peers]
        return neighbors_state

    def tearDown(self):
        self.step.genStep("Remove the ospf config on ECVA")
        self.step.genInfo("Removing interface")
        rest_data = {}
        segment_id = self.get_segment_id('Default')
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, rest_data, self.sps[4])
        self.step.genInfo("Removing the area")
        rest_data[str(segment_id)]={}
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, rest_data, self.sps[4])
        self.step.genInfo("Disable Ospf on the appliance")
        rest_data = {"redistMapToOSPF": 'default_rtmap_to_ospf', "enable": False, "routerId": (lab_credentials.get('ip_0381')), "opaque_enable": False}
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, rest_data, self.sps[4])
        self.vrs[1]["vr_sess"].execute("config terminal\n")
        self.vrs[1]["vr_sess"].execute(f"no router ospf 1\n")
        self.vrs[1]["vr_sess"].execute(f"exit\n")
        clearAllTgInfos(self.tgs)
        clearAllVRInfo(self.vrs)
        for ses in self.spsessions:
            ses.execute('active-flows reset-all')
            ses.close()


