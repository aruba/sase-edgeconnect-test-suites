import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_definition,
    pytest.mark.test_avc_app_definition_traffic_to_dpi_acl_policy
]
class TestAVCAppDefinitionTrafficToDPIACLPolicy(SystemVxoaAvcAppDefinitionTemp,TestCase):
    """
    VXOA-30488: AVC_App Definition_DPI_Traffic to ACL Policy
    author: jli
    """

    def init(self):
        self.onlyTestTraffic = True
        self.app_definition_type = self.drive_data['app_definition_type'][5]
        self.protocol_name = "icmp"
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))
        if  self.beyond9600:
            self.protocol_name = "icmp_echo"

    def before(self):
        self.configACLPolicy()
        self.configRoutePolicy()
        self.addLanRoutes()

    def sendTafficDPI(self):
        for i,sess in enumerate(self.spsessions):
            sess.execute('active-flows reset-all')
        time.sleep(3)

        self.verifyFlowDetailsProtocol()

        self.abortFlows()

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
            sess.execute('access-list %s 10 permit matchstr protocol:%s' % (self.acl_name, self.protocol_name))
        time.sleep(3)

    def sendFlow(self):
        self.abortFlows()
        self.step.genStep('Send traffic')
        pinging(self.tgb, self.tga)
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

    def abortFlows(self):
        self.step.genStep('Stop existing ping flow(s)')
        pingAbort(self.tgb)
        pingAbort(self.tga)
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

    def verifyFlowDetailsProtocol(self, loops=10, priority='10'):
        self.step.genStep('Verify flow is displayed.')
        details_flag = 0

        for i in range(loops):
            self.step.genStep('Loop [%s]----Verify flow details.' % (i))
            self.sendFlow()

            details = self.getFlowDetailRest(col=3, val=self.protocol_name)['General']
            route_priority = None
            for key in details['Route']:
                if 'Priority in Map' in key:
                    self.step.genInfo('%s Key contains "Priority in Map"' % key)
                    route_priority = details['Route'][key]
            self.step.genInfo(
                'In the current flow detail, About route, Expected map: map1, priority: %s.' % route_priority)
            if route_priority is None:
                self.step.genInfo('"Priority in Map" not found in %s' % details['Route'])
            self.step.genStep('Adding version check for 9.5.0 as per change VXOA-72400')
            if not self.beyond950:
                if details['Route']['Map Name'] == 'map1' and re.match(str(priority), route_priority) is not None:
                    self.step.genInfo('In the current flow detail, About route, Expected map: map1, priority: %s.' % priority)
                    application = re.findall(r'(.*)\s', details['Route']['Application'])
                    dpi = re.findall(r'\((.*)\)', details['Route']['Application'])
                    self.step.genInfo('dpi:%s' % dpi)
                    assert_equal(application[0].lower(), self.protocol_name)
                    assert_true(dpi[0] in ['dpi','port-protocol'])
                    self.step.genInfo('In the current flow detail, Expected Protocol: %s Expected Application: %s.' % (
                    self.protocol_name, details['Route']['Application']))
                    self.step.genInfo('Verification that the traffic go through the setting Route Policies matched acl.')

                    details_flag = 1
                    break
            else:
                if details['Route']['Map Name'] == 'Built-in Policy' and re.match(str('Enforce Return Path'), route_priority) is not None:
                    self.step.genInfo(
                        'In the current flow detail, About route, Expected map: map1, priority: %s.' % priority)
                    application = re.findall(r'(.*)\s', details['Route']['Application'])
                    dpi = re.findall(r'\((.*)\)', details['Route']['Application'])
                    self.step.genInfo('dpi:%s' % dpi)
                    assert_equal(application[0].lower(), self.protocol_name)
                    assert_true(dpi[0] in ['dpi', 'port-protocol'])
                    self.step.genInfo('In the current flow detail, Expected Protocol: %s Expected Application: %s.' % (
                        self.protocol_name, details['Route']['Application']))
                    self.step.genInfo(
                        'Verification that the traffic go through the setting Route Policies matched acl.')

                    details_flag = 1
                    break

        if details_flag == 0:
            assert_true(False, "Don't find that the app definition match route rules in the current flow.")

        time.sleep(5)

    def after(self):
        self.deleteLanRoutes()
        self.deleteAllACLPolicies()

    def test_AVCAppDefinitionTrafficToDPIACLPolicy(self):
        self.systemVxoaAvcAppDefinitionTemp()
