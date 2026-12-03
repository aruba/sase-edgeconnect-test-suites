import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_groups,
    pytest.mark.test_avc_app_groups_traffic_rule_delete
]
class TestAVCAppGroupsTrafficRuleDelete(SystemVxoaAvcAppGroupsTemp,TestCase):
    """
    VXOA-30838: AVC_App Groups_Delete access-list, route-map, qos-map and opt-map with app-group using CLI commands and verify it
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
        self.configQosPolicy()
        self.configOptPolicy()
        self.addLanRoutes()

        self.sentTraffic()
        self.verifyFlowDetails()

        self.step.genStep('Abort traffic...')
        abortSendTrafficsByIperf(self.tgb, self.tga)

        self.deletePolicies()

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match acl %s' % self.acl_name)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep('Add QOS policy on appliance %s ' % app)
            sess.execute('qos-map map1 10 match acl %s' % self.acl_name)
            sess.execute('qos-map map1 10 set traffic-class 1 lan-qos trust-lan wan-qos trust-lan')
        time.sleep(3)

    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep('Add opt policy on appliance %s ' % app)
            sess.execute('opt-map map1 10 match acl %s' % self.acl_name)
            sess.execute('opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable')
        time.sleep(3)

    def verifyFlowDetails(self, loops=10, other_app='no', ports=[], priority='10'):
        self.step.genStep('Verify flow is displayed.')
        flag = 0

        for i in range(loops):
            flows = self.getFlows([3, 17, 26, 27], other_app, ports=ports)
            self.step.genInfo("---------Loop %s: %s." % (i + 1, flows))
            for j in range(len(flows)):
                if flows[j][0].lower() == self.application_name.lower() and flows[j][1] == str(self.port):
                    self.step.genStep('Application: %s and Port: %s, show in the current flow' % (self.application_name, str(self.port)))

                    flow_details = self.getFlowDetailRest(val=str(self.port))
                    details = flow_details['General']
                    route_priority = None
                    for key in details['Route']:
                        if 'Priority in Map' in key:
                            self.step.genInfo('%s Key contains "Priority in Map"' % key)
                            route_priority = details['Route'][key]
                    self.step.genInfo(
                        'In the current flow detail, About route, Expected map: map1, priority: %s.' % route_priority)
                    if route_priority is None:
                        self.step.genInfo('"Priority in Map" not found in %s' % details['Route'])
                    self.policy = ['QoS', 'Route']
                    for option in self.policy:
                        assert_equal(details[option]['Map Name'], 'map1')
                        assert_true(re.match(str(priority), route_priority) is not None)
                        if option == 'Route':
                            assert_equal(details[option]['Application Group'], self.app_group_name)
                            self.step.genInfo('In the current flow detail, About route, Expected map: map1, priority: %s, Application Group: %s' % (priority, self.app_group_name))
                        else:
                            self.step.genInfo('In the current flow detail, About %s, Expected map: map1, priority: %s.' % (option, priority))

                        if priority == '10':
                            self.step.genInfo('Verification that the traffic go through the setting %s Policies.' % option)
                        else:
                            self.step.genInfo('Verification that the traffic go through the default %s Policies.' % option)

                    flag = 1
                    break
            if flag == 1:
                break
            else:
                time.sleep(1)

        if flag == 0:
            assert_true(False, "Don't find the matched app group in the current flow.")

    def deletePolicies(self):
        self.deleteLanRoutes()
        self.step.genStep('Delete route policy on both appliance')
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])

        self.step.genStep('Delete Opt policy on both appliance')
        deleteOptPolicies(self.spsessions[0])
        deleteOptPolicies(self.spsessions[1])

        self.step.genStep('Delete Qos policy on both appliance')
        deleteQoSPolicies(self.spsessions[0])
        deleteQoSPolicies(self.spsessions[1])

        self.step.genStep('Delete ACL policy on both appliance')
        self.deleteAllACLPolicies()

        self.sentTraffic()

        self.verifyFlowDetails(loops=10, other_app='no', ports=[], priority='default')

        self.step.genStep('Abort traffic...')
        abortSendTrafficsByIperf(self.tgb, self.tga)

    def after(self):
        self.deleteAppGroups()
        self.deleteAppDefinition()

    def test_AVCAppGroupsTrafficRuleDelete(self):
        self.systemVxoaAvcAppGroupsTemp()
