import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.system_vxoa_bgp_local_asn,
    pytest.mark.Test_BGP_Local_ASN_TC_04
]
class Test_BGP_Local_ASN_TC_04(SystemVxoaBGPLocalASNTemp, TestCase):
    """
    VXOA-50328: BGP Local ASN - TC4: Enable Include BGP local ASN
                and verify appliance redistributes iBGP learned route with its own ASN to other SP peers.
    author: jhuang
    """
    def init(self):
        self.vr_and_sp_setup = 1
        self.vr_and_sp_reset = 0
        self.subnet_shared_matrix = {
            '0': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'enable',
                'adv_bgp_community': ['enable', '5:55,6:666,7:7777']
            },
            '1': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'enable',
                'adv_bgp_community': ['enable', '890:12345']
            }
        }

    def modifySubnetSharedSettings(self):
        self.configSubnetSharedOnSP()

    def additionalTestingAndValidation(self):
        self.step.genStep("Change the iBGP on VR1 to be branch type peer for testing")
        if self.is_821x:
            self.spsessions[0].execute(('bgp neighbor ' + lab_credentials.get('ip_1241') + ' remote-as 100'))
            self.spsessions[0].execute(('bgp neighbor ' + lab_credentials.get('ip_1241') + ' type Branch'))
        else:
            self.spsessions[0].execute(('bgp neighbor ' + lab_credentials.get('ip_1241') + ' remote-as 100 branch'))
        self.spsessions[0].execute('wr m')

        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        self.step.genStep("Verify appliance advertises the ibgp learned route to remote peers with its own ASN.")
        # ASN
        exp_ibgp_route = self.bgp_on_vr['0']['subnet']
        self.step.genStep("exp_ibgp_route: %s" % exp_ibgp_route)
        exp_asn = self.bgp_on_sp['0']['config'][1]
        ret66 = self.BGPCli.verifyIncludeBGPLocalASN(self.spsessions[1], exp_ibgp_route, exp_asn, True)
        assert_true(ret66)

    def after(self):
        self.step.genStep("Change the iBGP on VR1 back to be pe-router type peer")
        if self.is_821x:
            self.spsessions[0].execute(('bgp neighbor ' + lab_credentials.get('ip_1241') + ' remote-as 100'))
            self.spsessions[0].execute(('bgp neighbor ' + lab_credentials.get('ip_1241') + ' type PE-router'))
        else:
            self.spsessions[0].execute(('bgp neighbor ' + lab_credentials.get('ip_1241') + ' remote-as 100 pe-router'))
        self.spsessions[0].execute('wr m')
        time.sleep(15)

    def test_BGP_Local_ASN_TC_04(self):
        self.systemVxoaBGPLocalASNTemp()
