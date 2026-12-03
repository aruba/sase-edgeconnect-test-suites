import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_groups,
    pytest.mark.test_avc_app_groups_traffic_acl
]
class TestAVCAppGroupsTrafficAcl(SystemVxoaAvcAppGroupsTemp,TestCase):
    """
    VXOA-30827: AVC_App Groups_Create acl with app-group using CLI commands and verify it
    author: jli
    """

    def init(self):
        self.port = 1011
        self.protocol = 6
        self.application_name = "tcp_port_new"
        self.protocol_desc = "tcp_port_new"

        self.app_group_name = "test_new_app_group"

    def before(self):
        self.createPortProtocol()
        self.verifyPortProtocolOnGMS()
        self.verifyPortProtocolOnAppliance()

        self.createAppGroups()
        self.verifyUserDefinitionAppGroups()

        self.configACLPolicy()
        self.configRoutePolicy()
        self.addLanRoutes()

        self.sentTraffic()
        self.verifyFlowDetails()

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match acl %s' % self.acl_name)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def after(self):
        self.step.genStep('Abort traffic...')
        abortSendTrafficsByIperf(self.tgb, self.tga)

        self.deleteLanRoutes()
        self.step.genStep('Delete route policy on both appliance')
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])

        self.step.genStep('Delete ACL policy on both appliance')
        self.deleteAllACLPolicies()

        self.deleteAppGroups()
        self.deleteAppDefinition()

    def test_AVCAppGroupsTrafficAcl(self):
        self.systemVxoaAvcAppGroupsTemp()
