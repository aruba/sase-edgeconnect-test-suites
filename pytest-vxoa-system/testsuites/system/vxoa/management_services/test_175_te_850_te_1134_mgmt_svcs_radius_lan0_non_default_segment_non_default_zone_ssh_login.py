import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_radius_tacacs,
    pytest.mark.test_175_te_850_te_1134_mgmt_svcs_radius_lan0_non_default_segment_non_default_zone_ssh_login
]
class TestTe850Te1134MgmtSvcsRadiusLan0NonDefaultSegmentNonDefaultZoneSshLogin(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-72269: TE-850, TE-1134 - Verification of Radius authentication using ssh login.
    Radius server is on non default segment and using non default zone.
    features: management services, Authentication, Radius
    Steps:
    1. Update deployment, lan0 -> Blue segment on SPA and SPB.
    2. Add security policy to allow from blue zone to blue zone & blue segment to blue segment.
    3. Change Management service Radius/Tacacs+ interface to non default segment interface.
    4. Empty the Radius/Tacacs+ configuration SPA.
    5. Add Radius server config on SPA.
    6. Verify ssh login from wanem to SPA using radius server user credentials.
    7. Change the radius server secret key to 'test@123'
    8. Verify ssh login from wanem to SPA using radius server user credentials after changing secret key.
    9. Change the radius server secret key back to original key 'testing123'
    10. Verify ssh login from wanem to SPA using radius server user credentials after changing secret key back to original key.

    author: npadala
    """
    def init(self):
        self.interfaces = [self.dep_interfaces[1]]
        self.zones = [self.all_zones[0]]
        self.vrfs = [self.all_segments[0]]
        self.tga = createSpecificTgInfos([self.local_tg1], 'full')[0]["tgsess"]
        self.tga_eth1 = self.local_tg1_dpip
        self.wanem_sess = createWanemCliSession()

        self.authorization_info_deault_group = ['admin', 'monitor']
        self.default_group = self.authorization_info_deault_group[0]
        # ['remote-first', 'local-only', 'remote-only']
        self.authorization_map_order = ['remote-first', 'local-only', 'remote-only']
        self.map_order = self.authorization_map_order[0]
        self.step.genStep("Get default authentication data on SPA and save it")
        self.authentication_json_data = self.getAuthenticationByRest()
        self.original_authentication = copy.deepcopy(self.authentication_json_data)
        if "default-group" in self.original_authentication.get('aaa').get('author'):
            self.author = {
                "default-group": "%s" % self.default_group,
                "map-order": "%s" % self.map_order
            }
        elif "default-user" in self.original_authentication.get('aaa').get('author'):
            self.author = {
                "default-user": "%s" % self.default_group,
                "map-order": "%s" % self.map_order
            }

        self.server_auth_types = ['radius']
        self.authentication_order = ['radius', None, 'local']
        self.test_server = self.tga
        self.host = self.tga_eth1
        self.auth_port = 1812
        self.orig_key = 'testing123'
        self.test_key = 'test@123'
        self.timeout = 3
        self.retransmit = 1
        self.server_configuration = {
            "radius":
                [
                    {"host": self.host, "auth_port": self.auth_port, "key": self.orig_key, "timeout": self.timeout,
                     "retransmit": self.retransmit}
                ],
            "tacacs": []
        }
        self.is_default_key = True

    def test_175_te_850_te_1134_mgmt_svcs_radius_lan0_non_default_segment_non_default_zone_ssh_login(self):
        cmd_output = self.tga.execute("systemctl status radiusd")
        assert_true("Active: active (running)" in cmd_output,
                    'radius server is not up on %s.' % self.tga.session['name'])
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.interfaces[0]], only_vrf_update=True, vrfs=[self.vrfs[0]], zones=[self.zones[0]])
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.interfaces[0]], only_vrf_update=True, vrfs=[self.vrfs[0]], zones=[self.zones[0]])
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0],
                                  src_segment=self.dep_vrfs[1], dst_segment=self.dep_vrfs[1], action="allow")
        self.updateMGMTServices(self.sp1['name'], aaa=self.interfaces[0])
        self.setEmptyAAAServers(self.original_authentication, self.server_auth_types)
        self.changeRadiusServerSecretKey(server_session=self.test_server, key=self.orig_key)
        self.postAuthenticationByRest(self.original_authentication, self.authentication_json_data, self.authentication_order, self.default_group, self.map_order)
        self.step.genStep("Verify SSH login with correct login/password")
        self.verifySSHLoginWithCorrectLoginAccount(self.wanem_sess, self.sp1)
        self.step.genInfo("Change key to test key and verify ssh login")
        self.server_configuration = {
            "radius":
                [
                    {"host": self.host, "auth_port": self.auth_port, "key": self.test_key, "timeout": self.timeout,
                     "retransmit": self.retransmit}
                ],
            "tacacs": []
        }
        self.changeRadiusServerSecretKey(server_session=self.test_server, key=self.test_key)
        self.is_default_key = False
        self.postAuthenticationByRest(self.original_authentication, self.authentication_json_data, self.authentication_order, self.default_group, self.map_order)
        self.step.genStep("Verify SSH login with correct login/password")
        self.verifySSHLoginWithCorrectLoginAccount(self.wanem_sess, self.sp1)

        self.step.genInfo("Change key to original key and verify ssh login")
        self.server_configuration = {
            "radius":
                [
                    {"host": self.host, "auth_port": self.auth_port, "key": self.orig_key, "timeout": self.timeout,
                     "retransmit": self.retransmit}
                ],
            "tacacs": []
        }
        self.changeRadiusServerSecretKey(server_session=self.test_server, key=self.orig_key)
        self.is_default_key = True
        self.postAuthenticationByRest(self.original_authentication, self.authentication_json_data, self.authentication_order, self.default_group, self.map_order)
        self.step.genStep("Verify SSH login with correct login/password")
        self.verifySSHLoginWithCorrectLoginAccount(self.wanem_sess, self.sp1)

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], aaa="any")
        if not self.is_default_key:
            self.changeRadiusServerSecretKey(server_session=self.test_server, key=self.orig_key)
        self.restoreDefaultSshLogin()
        response = appliancePost(RestURL.AUTHENTICATION, self.original_authentication)
        self.step.genInfo(response)
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.dep_interfaces[1]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)
        self.tga.close()
        closeWanemCliSession(self.wanem_sess)
        for sess in self.allspsessions:
            sess.close()

