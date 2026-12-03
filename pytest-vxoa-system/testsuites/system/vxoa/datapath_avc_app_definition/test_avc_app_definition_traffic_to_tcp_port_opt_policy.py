import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_definition,
    pytest.mark.test_avc_app_definition_traffic_to_tcp_port_opt_policy
]
class TestAVCAppDefinitionTrafficToTCPPortOptPolicy(SystemVxoaAvcAppDefinitionTemp,TestCase):
    """
    VXOA-30596: AVC_App Definition_tcp_port_Traffic to Opt Policy
    author: jli
    """

    def init(self):
        self.app_definition_type = self.drive_data['app_definition_type'][2]
        self.port = 1011
        self.protocol = 6
        self.protocol_name = "tcp_port_test"
        self.protocol_desc = "test_TCP_Port"
        self.onlyTestTraffic = True
        self.policy = 'Optimization'

    def before(self):
        self.createAppDefinition()
        self.verifyAppDefinitionOnGMS()
        self.verifyAppDefinitionOnAppliance()
        self.configRoutePolicy()
        self.addLanRoutes()
        self.configOptPolicy()

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr protocol:tcp,either_port:%s' % self.port)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep('Add opt policy on appliance %s ' % app)
            sess.execute('opt-map map1 10 match matchstr protocol:tcp,either_port:%s' % self.port)
            sess.execute('opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable')
        time.sleep(3)

    def after(self):
        self.deleteLanRoutes()
        deleteOptPolicies(self.spsessions[0])
        deleteOptPolicies(self.spsessions[1])

    def test_AVCAppDefinitionTrafficToTCPPortOptPolicy(self):
        self.systemVxoaAvcAppDefinitionTemp()
