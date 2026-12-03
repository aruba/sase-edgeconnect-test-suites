import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_definition,
    pytest.mark.test_avc_app_definition_traffic_to_udp_port_acl_policy
]
class TestAVCAppDefinitionTrafficToUDPPortAclPolicy(SystemVxoaAvcAppDefinitionTemp,TestCase):
    """
    VXOA-30599: AVC_App Definition_udp_port_Traffic to ACL Policy
    author: jli
    """

    def init(self):
        self.app_definition_type = self.drive_data['app_definition_type'][1]
        self.port = 1015
        self.protocol = 17
        self.protocol_name = "udp_port_test"
        self.protocol_desc = "test_UDP_Port"
        self.onlyTestTraffic = True

    def before(self):
        self.configACLPolicy()
        self.createAppDefinition()
        self.verifyAppDefinitionOnGMS()
        self.verifyAppDefinitionOnAppliance()
        self.configRoutePolicy()
        self.addLanRoutes()

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match acl %s' % self.acl_name)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def configACLPolicy(self):
        self.step.genStep('Add ACL policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep('Add acl policy on appliance %s ' % app)
            sess.execute('access-list %s 10 permit matchstr protocol:udp,either_port:%s' % (self.acl_name, self.port))
        time.sleep(3)

    def after(self):
        self.deleteLanRoutes()
        self.deleteAllACLPolicies()

    def test_AVCAppDefinitionTrafficToUDPPortAclPolicy(self):
        self.systemVxoaAvcAppDefinitionTemp()
