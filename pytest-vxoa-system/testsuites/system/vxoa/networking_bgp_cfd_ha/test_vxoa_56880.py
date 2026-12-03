import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_56880,
    pytest.mark.bgp_cfd_ha
]
class test_vxoa_56880(SystemVxoaBGPCFD, TestCase):
    '''
    VXOA-60368: VXOA-56880 BGP Outbound to PE advertises Edge HA addresses (169.254.x.x)
    author: rbaranwal
    '''

    def init(self):
        self.HA_appliances = self.drive_data['HA_appliances']
        self.HA_interfaces = self.drive_data['HA_interfaces']
        self.sp1_wan0_ip = self.tb_params['ecvb-wan0-ip']
        self.ha_network = (lab_credentials.get('ip_2853') + '/24')
        self.vr1_g1_ip = self.tb_params['VR1-G1']
        self.appliance_config = {'asn': '100', 'rtr_id': (lab_credentials.get('ip_0013'))}
        self.bgp_config_neigh_appliance = {"remote_as": 200, 'n_ip': self.vr1_g1_ip,
                                           'type': 'branch', 'rtmap_inbound': 'default_rtmap_bgp_inbound_br',
                                           'rtmap_outbound': 'default_rtmap_bgp_outbound_br', 'lcl_interface': 'wan0',
                                           'directly_connected': False}
        self.bgp_config_vr = ['router bgp 200', ' bgp log-neighbor-changes',
                              'redistribute connected', 'redistribute static',
                              'neighbor {} remote-as 100'.format(self.sp1_wan0_ip),
                              'neighbor {} ebgp-multihop 255'.format(self.sp1_wan0_ip),
                              'neighbor {} update-source GigabitEthernet1'.format(self.sp1_wan0_ip),
                              'exit', 'exit']

    def test_vxoa_56880(self):
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[0])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[0])
        self.DisableBGP(self.sps[1])
        self.DeleteBGPNeighbor(self.sps[0], '')
        self.DeleteBGPNeighbor(self.sps[1], '')
        self.step.genStep("Configure HA")
        self.createHAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1],
                           haint1=self.HA_interfaces[0],
                           haint2=self.HA_interfaces[1], hasubnet=self.ha_network, mask=30, vlanstart=100)
        self.enableSubnetSharing()
        self.step.genStep("Configure BGP on Appliance %s" % self.sps[0]['name'])
        self.configbgp(self.sps[1], **self.appliance_config)
        self.ConfigBGPNeighbour(self.sps[1], **self.bgp_config_neigh_appliance)
        self.step.genStep("Configure BGP on VR %s" % self.vrs[0]['name'])
        self.ConfigVR(self.bgp_config_vr, VR=self.vrs[0])
        self.show_vr_config(self.vrs[0])
        assert_true(self.ValidateBGPStatus(self.vr1_g1_ip, appliance=self.spsessions[1], retry=30))
        assert_false(self.verify_VR_routes(self.vrs[0], (lab_credentials.get('ip_2853') + '/30'), skip_mask=True))
        assert_false(self.verify_VR_routes(self.vrs[0], (lab_credentials.get('ip_2856') + '/30'), skip_mask=True))
        assert_false(self.verify_VR_routes(self.vrs[0], (lab_credentials.get('ip_2859') + '/30'), skip_mask=True))

    def tearDown(self):
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[0])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[0])
        self.DisableBGP(self.sps[1])
        self.DeleteBGPNeighbor(self.sps[0], '')
        self.DeleteBGPNeighbor(self.sps[1], '')
        self.deleteHAgroup()
