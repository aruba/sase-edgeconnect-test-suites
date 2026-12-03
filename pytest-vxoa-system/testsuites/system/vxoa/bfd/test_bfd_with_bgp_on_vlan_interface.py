import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_bfd,
    pytest.mark.test_bfd_with_bgp_on_vlan_interface
]
class TestBfdWithBgpOnVlanInterface(SystemVxoaVrfBfdTemp, TestCase):
    """
    Bring up BGP session between SP and VR box on vlan interface and enable BFD session with default timer setting - in Default Segment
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
        self.sp1_asn = 100
        self.vr_asn = 100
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

    def test_bfd_with_bgp_on_vlan_interface(self):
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
        """
        self.step.genStep("Configure OSPF on appliance %s" % self.sp1['name'])
        self.enable_ospf_sp(self.sp1, segment=self.default_vrf, rtr_id=self.rtr_id_sp, redist_map=self.default_ospf_rtmap)
        self.add_ospf_area_sp(self.sp1, segment=self.default_vrf, area=self.ospf_area_sp)
        self.config_ospf_intfs_sp(self.sp1, self.sp_sub_intf, segment=self.default_vrf)

        self.step.genStep("Configure OSPF on VR %s" % self.sp1_default_vrf_vr)
        self.config_ospf_vr(self.vrs[0]['vr_sess'], config=self.vr_ospf_config)
        self.config_bfd_vr(self.vrs[0]['vr_sess'], intf_list=[self.vr_sub_intf], ospf_pr=self.ospf_pr_id)
        """
        self.step.genStep("Configure bgp on VR %s" % self.sp1_default_vrf_vr)
        self.config_bgp_on_vr(self.vrs[0]['vr_sess'], rtr_id=self.rtr_id_vr, neighbor=self.sp_sub_intf_ip, asn=self.vr_asn,
                              remote_asn=self.sp1_asn, from_interface=self.vr_sub_intf, bfd=True,
                              networks=[])
        self.step.genStep("Configure bgp on appliance %s in vrf %s" % (self.sp1['name'], self.default_vrf))
        default_vrf_bgp_config = {'rtr_id': self.rtr_id_sp, 'asn': self.sp1_asn}
        self.config_bgp_on_sp(self.sp1, vrfname=self.default_vrf, **default_vrf_bgp_config)
        self.step.genStep("Configure bgp neighbour on appliance %s for vrf %s" % (self.sp1['name'], self.default_vrf))
        default_vrf_bgp_nbr_config = {'n_ip': self.vr_sub_intf_ip, 'remote_as': self.vr_asn, 'bfd_desired': True,
                                      'rtmap_inbound': self.default_bgp_rtmap_in,
                                      'rtmap_outbound': self.default_bgp_rtmap_out}
        self.config_bgp_neighbor_on_sp(self.sp1, vrfname=self.default_vrf, **default_vrf_bgp_nbr_config)

        self.config_bfd_vr(self.vrs[0]['vr_sess'], intf_list=[self.vr_sub_intf], ospf_pr=self.ospf_pr_id)

        time.sleep(30)
        self.step.genStep("Verify bgp neighbor state")
        assert_true(self.ValidateBGPStatus(self.vr_sub_intf_ip, appliance=self.spsessions[0], vrf_name=self.default_vrf, retry=20))
 
        self.step.genStep("Verify bfd state")
        self.verify_bfd_state(self.sp1, segment=self.default_vrf, local_ip=self.sp_sub_intf_ip, \
                 remote_ip=self.vr_sub_intf_ip, \
                 local_intf="any", state="Up")

    def tearDown(self):
        for sp in self.sps:
            self.enable_bfd_globally(sp, enable=False)
        self.step.genStep("Unconfigure BFD from VR %s interface" % self.vrs[0]['name'])
        self.unconfig_bfd_vr(self.vrs[0]['vr_sess'], intf_list=[self.sp_sub_intf])
        self.step.genStep("Unconfigure bgp on VR %s" % self.sp1_default_vrf_vr)
        self.unconfig_bgp_on_vr(self.vrs[0]['vr_sess'])
        self.step.genStep("Unconfigure BGP on appliance %s from vrf %s" % (self.sp1['name'], self.default_vrf))
        self.unconfig_bgp_neighbor_on_sp(self.sp1, vrfname=self.default_vrf, nbr_ip=self.vr_sub_intf_ip)
        self.unconfig_bgp_on_sp(self.sp1, vrfname=self.default_vrf)
        self.del_sub_interface(self.sp1, self.sp1_intf_to_default_vrf_vr, self.sp_sub_intf_ip, vlan=self.vlan_100)
        vr1_cmds = ["conf t", "no interface %s.%s" % (self.default_vrf_vr_intf_to_sp1, self.vlan_100), "end"]
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=vr1_cmds)

