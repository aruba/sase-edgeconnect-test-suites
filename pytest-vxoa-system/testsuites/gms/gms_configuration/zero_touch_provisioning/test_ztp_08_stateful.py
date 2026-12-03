import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.zero_touch_provisioning,
    pytest.mark.test_ztp_stateful
]
class TestZTPStateful(GmsZeroTouchProvisioningTemp,unittest.TestCase):
    """
    VXOA-28421 Zero Touch Provisioning_Verify ZTP with firewall state Stateful
    author: rwei
    """
    def init(self):
        self.mode = self.dp.el['button router']
        self.appliance = ApMgmGlobals.getApplianceByIndex('B')
        lan_ipmask = self.params['vxb-lan0-ip'] + '/24'
        wan_ipmask = self.params['vxb-wan0-ip'] + '/26'
        wan_nexthop = self.params['wanem-eth2']
        self.cfg_deployment = [[['lan0',lan_ipmask,'','','None']],[['wan0','','','','None','Stateful',False]]]
        self.exp_deployment = [[['lan0',lan_ipmask,'','','None']],[['wan0',wan_ipmask,'',wan_nexthop,'None','Stateful',False]]]
        
    def verifyHostname(self):
        self.step.genStep('Verify Hostname')
        new_ec = [x for x in getGmsRestSession(GmsRestURL.APPLIANCE) if x['serial'].replace('-', '') == self.serial][0]
        self.new_nepk = new_ec['nePk']
        self.step.genInfo('Expected Hostname: %s Actual Hostname: %s' % (self.hostname, new_ec['hostName']))
        assert_equal(self.hostname, new_ec['hostName'])
        
    def verifyLicense(self):
        self.step.genStep('Verify License')
        rest_lic_all = getGmsRestSession(GmsRestURL.LICENSE_PORTAL_APPLIANCE)
        rest_lic = [x for x in rest_lic_all if x['serial'] == self.serial][0]
        self.step.genInfo('License Rest: %s' % rest_lic)
        assert_true(rest_lic['isPortalLicensed'])
        assert_true(rest_lic['enabled'])
        assert_true(rest_lic['licenses']['fx']['base']['enable'])
        
    def verifyDeployment(self):
        self.step.genStep('Verify Deployment')
        self.rest_deployment = getGmsRestSession(GmsRestURL.DEPLOYMENT_NEPK % self.new_nepk)
        if self.mode == 'Router':
            rest_data = self.cw.parseRouterRest(self.rest_deployment)
        elif self.mode == 'Bridge':
            rest_data = self.cw.parseDeploymentBridgeRest(self.rest_deployment)
        self.step.genInfo('Expected Deployment: %s Actual Deployment: %s' % (self.exp_deployment, rest_data))
        assert_equal(self.exp_deployment, rest_data)
        
    def verifyLabels(self):
        self.step.genStep('Verify Labels')
        app_wan_labels = self.cw.parseWANLabels(self.rest_deployment)
        app_lan_labels = self.cw.parseLANLabels(self.rest_deployment)
        self.gms_wan_labels.append('None')
        self.gms_lan_labels.append('None')
        self.step.genInfo('WAN Labels: %s LAN Labels: %s' % (app_wan_labels, app_lan_labels))
        assert_true(assertRecordsEqual(app_wan_labels, self.gms_wan_labels))
        assert_true(assertRecordsEqual(app_lan_labels, self.gms_lan_labels))
        
    def verifyExtra(self):
        self.step.genStep('Restore Deployment')
        self.rest_deployment['modeIfs'][0]['applianceIPs'][0]['harden'] = 0
        self.rest_deployment['modeIfs'][1]['applianceIPs'][0]['harden'] = 0
        self.step.genInfo('Deployment: %s' % self.rest_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.new_nepk, self.rest_deployment)
        
    def test_ZTPStateful(self):
        self.gmsZeroTouchProvisioning()
