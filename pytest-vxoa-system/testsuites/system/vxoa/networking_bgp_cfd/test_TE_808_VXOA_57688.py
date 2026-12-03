import lab_credentials
import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.test_TE_808_VXOA_57688,
    pytest.mark.bgp_cfd_nonvrf
]
class testTE808(SystemVxoaBGPCFD, TestCase):
    '''
    VXOA-60749: TE-808 route not removed from vrf RTM
    author: rbaranwal
    '''
    def init(self):
        self.bgp_default = self.drive_data['Bgp_default']
        self.bgp_red = self.drive_data['Bgp_red']
        self.sp_ix_d = int(self.bgp_default[0])
        self.vr_ix_d = int(self.bgp_default[1])
        self.sp_ix_r = int(self.bgp_red[0])
        self.vr_ix_r = int(self.bgp_red[1])
        self.subnet = (lab_credentials.get('ip_2300'))

        self.appliance_config = {'asn': '100', 'rtr_id': (lab_credentials.get('ip_0013'))}
        self.bgp_config_neigh_appliance1 = {"remote_as": 200, 'n_ip': self.tb_params[self.bgp_default[3]],
                                           'type': 'branch', 'rtmap_inbound': 'default_rtmap_bgp_inbound_br',
                                           'rtmap_outbound': 'default_rtmap_bgp_outbound_br'}
        self.bgp_config_neigh_appliance2 = {"remote_as": 300, 'n_ip': self.tb_params['ecvb-wan0'],
                                            'type': 'PE-router', 'lcl_interface':'wan0', 'rtmap_inbound': 'default_rtmap_bgp_inbound_pe',
                                            'rtmap_outbound': 'default_rtmap_bgp_outbound_pe'}
        self.bgp_config_vr = ['router bgp 200', ' bgp log-neighbor-changes',
                              'redistribute connected', 'redistribute static',
                              'neighbor {} remote-as 100'.format(self.tb_params[self.bgp_default[2]]), 'exit', 'exit']
        self.remote_appliance_config = {'asn': '300', 'rtr_id': (lab_credentials.get('ip_0120'))}
        self.bgp_config_neigh_remote_appliance = {"remote_as": 100, 'n_ip': self.tb_params['ecva-wan0'],
                                                  'type': 'PE-router', 'lcl_interface':'wan0', 'rtmap_inbound': 'default_rtmap_bgp_inbound_pe',
                                                  'rtmap_outbound': 'default_rtmap_bgp_outbound_pe'}

    def test_TE_808_VXOA_57688(self):
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d], '')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r], '')
        self.step.genStep("Configure BGP on Appliance %s" % self.sps[self.sp_ix_d]['name'])
        self.configbgp(self.sps[self.sp_ix_d], **self.appliance_config)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d], **self.bgp_config_neigh_appliance1)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d], **self.bgp_config_neigh_appliance2)
        self.step.genStep("Configure BGP on VR %s" % self.vrs[self.vr_ix_d]['name'])
        self.ConfigVR(self.bgp_config_vr, VR=self.vrs[self.vr_ix_d])
        self.show_vr_config(self.vrs[self.vr_ix_d])
        self.step.genStep("Configure BGP on Appliance %s" % self.sps[self.sp_ix_r]['name'])
        self.configbgp(self.sps[self.sp_ix_r], **self.remote_appliance_config)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_r], **self.bgp_config_neigh_remote_appliance)
        self.create_static_route(self.sps[self.sp_ix_r], subnet=self.subnet+"/24", nhop=self.tb_params['VR5-G1'])
        static_route_vr = [('ip route {} 255.255.255.0 {}').format(self.subnet, self.tb_params['tga2-eth1'])]
        static_route_vr_unconfig = [('no ip route {} 255.255.255.0').format(self.subnet), 'exit']
        self.ConfigVR(static_route_vr, VR=self.vrs[self.vr_ix_d])
        time.sleep(120)
        self.ConfigVR(static_route_vr_unconfig, VR=self.vrs[self.vr_ix_d])
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED + "/vrfs/0", {"prefix":{}}, self.sps[self.sp_ix_r])
        time.sleep(120)
        assert_false(self.verify_routes(self.sps[0], self.subnet+'/24'))
        self.step.genStep("Verify routes not present in sh rtm rib output")
        output = self.spsessions[self.sp_ix_d].execute("show rtm rib")
        flag = False
        for line in output.split("\n"):
            if self.subnet in line:
                flag = True
                break
        assert_false(flag, "The route is still present in show rtm rib output")

    def after(self):
        self.step.genStep("Clear configuration")
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r], '')
        self.DisableBGP(self.sps[self.sp_ix_r])
