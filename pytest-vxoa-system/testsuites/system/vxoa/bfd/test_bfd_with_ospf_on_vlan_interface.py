import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_bfd,
    pytest.mark.test_bfd_with_ospf_on_vlan_interface
]
class TestBfdWithOspfOnVlanInterface(SystemVxoaVrfBfdTemp, TestCase):
    """
    Bring up OSPF session between SP and VR box on vlan interface and enable BFD session with default timer setting - in Default Segment 
    VXOA-XXXXX  
    author: lab_user
    """

    def init(self):
        self.sp_sub_intf_ip = self.drive_data["free_subnet_ip1"][0]
        self.vr_sub_intf_ip = self.drive_data["free_subnet_ip2"][0]
        self.vlan_100 = "100"
        self.update_dep_lan0_100 = [
            {
                "vrf": "Default",
                "zone": "Default",
                "label": "NoLabel",
                "ip": self.sp_sub_intf_ip,
                "vlan": self.vlan_100
            }]

        self.sp_sub_intf = self.sp1_intf_to_default_vrf_vr + "." + self.vlan_100
        self.vr_sub_intf = self.default_vrf_vr_intf_to_sp1 + "." + self.vlan_100

        self.rtr_id_sp = self.sp_sub_intf_ip
        self.rtr_id_vr = self.vr_sub_intf_ip
        self.ospf_area_sp = ('0.0.0.0')
        self.ospf_area_vr = 0
        self.ospf_pr_id = 100
        ip = self.sp_sub_intf_ip
        mask = 30
        self.sp_sub_intf_nw = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
        self.sp_sub_intf_nw = self.sp_sub_intf_nw.split("/")[0]
        self.ospf_wildcard_mask30 = (lab_credentials.get('ip_0003'))
        self.vr_ospf_config = {
            'process_id': self.ospf_pr_id,
            'router_id': self.rtr_id_vr,
            'redistribute': [],
            'networks': [
                [self.sp_sub_intf_nw, self.ospf_wildcard_mask30, self.ospf_area_vr]
            ]
        }

    def test_bfd_with_ospf_on_vlan_interface(self):
        self.step.genStep("Update deployment profile of ECVA with lan0.100 interface in Def segment and Def zone")
        self.add_sub_interface(self.sp1, self.sp1_intf_to_default_vrf_vr, self.sp_sub_intf_ip, vlan=self.vlan_100,
                               update_dep=self.update_dep_lan0_100[0], wanNexthop=self.vr_sub_intf_ip, mask=30, zone_update=True)

        vr1_cmds = ["conf t", "interface %s.%s" % (self.default_vrf_vr_intf_to_sp1, self.vlan_100),
                "encapsulation dot1q %s" % self.vlan_100, ("ip address %s 255.255.255.252") % self.vr_sub_intf_ip,
                "bfd interval 300 min_rx 300 multiplier 3", "end"]
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=vr1_cmds)

        for sp in self.sps:
            self.step.genStep("Enable BFD globally on appliance %s on segment %s" % (sp['name'], self.default_vrf)) 
            self.enable_bfd_globally(sp, segment=self.default_vrf, min_tx=300, min_rx=300, multiplier=3)
        for sp in self.sps:
            self.step.genStep("Verify that BFD got enabled globally on appliance %s on segment %s" % (sp['name'], self.default_vrf)) 
            self.verify_global_bfd_config(sp, segment=self.default_vrf, enable=True, min_tx=300, min_rx=300, multiplier=3)
        self.step.genStep("Configure OSPF on appliance %s" % self.sp1['name'])
        self.enable_ospf_sp(self.sp1, segment=self.default_vrf, rtr_id=self.rtr_id_sp, redist_map=self.default_ospf_rtmap)
        self.add_ospf_area_sp(self.sp1, segment=self.default_vrf, area=self.ospf_area_sp)
        self.config_ospf_intfs_sp(self.sp1, self.sp_sub_intf, segment=self.default_vrf)

        self.step.genStep("Configure OSPF on VR %s" % self.sp1_default_vrf_vr)
        self.config_ospf_vr(self.vrs[0]['vr_sess'], config=self.vr_ospf_config)
        self.config_bfd_vr(self.vrs[0]['vr_sess'], intf_list=[self.vr_sub_intf], ospf_pr=self.ospf_pr_id)

        time.sleep(30)
        self.step.genStep("Verify ospf neighbor state")
        assert_true(self.isOspfNeighborsStateFull(self.sp1, segment=self.default_vrf, neighbors=[self.rtr_id_vr]))
 
        self.step.genStep("Verify bfd state")
        self.verify_bfd_state(self.sp1, segment=self.default_vrf, local_ip=self.sp_sub_intf_ip, \
                 remote_ip=self.vr_sub_intf_ip, \
                 local_intf=self.sp_sub_intf, state="Up")

    def tearDown(self):
        for sp in self.sps:
            self.enable_bfd_globally(sp, enable=False)
        self.step.genStep("Unconfigure OSPF on appliance %s for vrf %s" % (self.sp1['name'], self.default_vrf))
        self.disable_ospf(self.sp1, segment='Default', del_areas_intf=True, interfaces=[self.sp_sub_intf], areas=[self.ospf_area_sp])
        self.step.genStep("Unconfigure OSPF from VR %s" % self.vrs[0]['name'])
        cmd_list = ['conf t', 'no router ospf %s' % self.ospf_pr_id, 'end']
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.del_sub_interface(self.sp1, self.sp1_intf_to_default_vrf_vr, self.sp_sub_intf_ip, vlan=self.vlan_100)
        vr1_cmds = ["conf t", "no interface %s.%s" % (self.default_vrf_vr_intf_to_sp1, self.vlan_100), "end"]
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=vr1_cmds)

