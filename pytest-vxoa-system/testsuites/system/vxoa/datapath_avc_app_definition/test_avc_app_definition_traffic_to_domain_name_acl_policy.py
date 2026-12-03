import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_definition,
    pytest.mark.test_avc_app_definition_traffic_to_domain_name_acl_policy,
    pytest.mark.skip()
]
class TestAVCAppDefinitionTrafficToDomainNameAclPolicy(SystemVxoaAvcAppDefinitionTemp,TestCase):
    """
    VXOA-30506: AVC_App Definition_domain_name_Traffic to ACL Policy
    author: jli
    """

    def init(self):
        self.app_definition_type = self.drive_data['app_definition_type'][3]
        self.domain = self.drive_data['domain'][0]
        self.domain_name = "towords"
        self.domain_desc = "www.towords.com"
        self.port = self.drive_data['dns_name'][1]
        self.onlyTestTraffic = True
        self.tga['tgsess'].execute('ip route add default via %s dev eth0' % self.drive_data['internet_ip'][0])  # <redacted-ip>
        self.tgb['tgsess'].execute('ip route add default via %s dev eth1' % self.tb_para['SP2_LAN0'])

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
            sess.execute('access-list %s 10 permit matchstr either_dns:%s' % (self.acl_name, self.domain))
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
        time.sleep(3)

    def after(self):
        self.deleteLanRoutes()
        self.deleteAllACLPolicies()

    def test_AVCAppDefinitionTrafficToDomainNameAclPolicy(self):
        self.systemVxoaAvcAppDefinitionTemp()
