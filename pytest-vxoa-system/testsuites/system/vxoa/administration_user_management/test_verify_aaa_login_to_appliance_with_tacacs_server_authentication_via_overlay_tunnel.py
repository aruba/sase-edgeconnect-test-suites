import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.systemtest_vxoa_aaa_mini,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_aaa_login_to_appliance_with_tacacs_server_authentication_via_overlay_tunnel
]
class TestVerifyAaaLoginToApplicanceWithTacacsServerAuthenticationViaOverlayTunnel(SystemVxoaUserAuthAAATemp,
                                                                                   TestCase):
    """
    VXOA-53526:
    Verification of Radius authentication when Servers are reachable via SP tunnel across other appliances
    author: lyang
    """

    def init(self):
        self.server_auth_types = ['tacacs']
        self.authentication_order = ['tacacs+', None, 'local']
        self.test_server = self.tgb
        self.host = self.tgb_eth1
        self.auth_port = 49
        self.auth_type = 'pap'
        self.orig_key = 'SP@123'
        self.test_key = 'Test@123'
        self.timeout = 3
        self.retransmit = 1

        self.server_configuration = {
            "radius": [],
            "tacacs":
                [
                    {"host": "%s" % self.host, "auth_port": self.auth_port, "auth_type": self.auth_type,
                     "key": self.orig_key, "timeout": self.timeout, "retransmit": self.retransmit}
                ]
        }
        self.is_default_key = True

    def before(self):
        self.removeMGMTRouteOnAppliance()
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.restoreInterfaces(self.spsessions, self.sps)
        self.enableLocalSubnets(status='enable')
        self.overlaysSetupAndApply()
        self.addMGMTRouteOnAppliance(spsession=self.spsessions[0])
        self.tunnel_name_spa = ["to_%s_MPLS-MPLS" % self.sps[1]["name"].upper(),
                                "to_%s_Internet-Internet" % self.sps[1]["name"].upper()]

    def test_verify_aaa_login_to_appliance_with_tacacs_server_authentication_via_overlay_tunnel(self):
        self.systemVxoaUserAuthAAATemp()
        self.step.genStep("Set RADIUS server default keys")
        self.changeTacacsServerSecretKey(server_session=self.test_server, key=self.orig_key)
        self.postAuthenticationByRest()
        self.step.genStep("Verify SSH login with correct login/password")
        self.verifySSHLoginWithCorrectLoginAccount()
        self.verifyFlowDetails(src_ip=self.spa_wan0, dst_ip=self.host,
                               exp_tx_action="to_%s" % self.sps[1]["name"].upper(),
                               port=self.auth_port, app="Tacacs", sp=self.sps[0])
        self.step.genInfo("Change key to test key and verify ssh login")
        self.server_configuration = {
            "radius": [],
            "tacacs":
                [
                    {"host": "%s" % self.host, "auth_port": self.auth_port, "auth_type": self.auth_type,
                     "key": self.test_key, "timeout": self.timeout, "retransmit": self.retransmit}
                ]
        }

        self.changeTacacsServerSecretKey(server_session=self.test_server, key=self.test_key)
        self.is_default_key = False
        self.postAuthenticationByRest()
        self.step.genStep("Verify SSH login with correct login/password")
        self.verifySSHLoginWithCorrectLoginAccount()
        self.step.genInfo("Change key to original key and verify ssh login")
        self.server_configuration = {
            "radius": [],
            "tacacs":
                [
                    {"host": "%s" % self.host, "auth_port": self.auth_port, "auth_type": self.auth_type,
                     "key": self.orig_key, "timeout": self.timeout, "retransmit": self.retransmit}
                ]
        }
        self.changeTacacsServerSecretKey(server_session=self.test_server, key=self.orig_key)
        self.is_default_key = True
        self.postAuthenticationByRest()
        self.step.genStep("Verify SSH login with correct login/password")
        self.verifySSHLoginWithCorrectLoginAccount()

    def tear_down(self):
        if not self.is_default_key:
            self.changeTacacsServerSecretKey(server_session=self.test_server, key=self.orig_key)
        else:
            pass
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.step.genStep('Delete management route on appliances')
        self.removeMGMTRouteOnAppliance()
        self.step.genStep("Restore tunnel on appliances.")
        resetTunnel()
