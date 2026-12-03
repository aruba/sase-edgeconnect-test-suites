import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_definition,
    pytest.mark.test_avc_app_definition_traffic_to_domain_name_opt_policy,
    pytest.mark.skip()
]
class TestAVCAppDefinitionTrafficToDomainNameOptPolicy(SystemVxoaAvcAppDefinitionTemp,TestCase):
    """
    VXOA-30505: AVC_App Definition_domain_name_Traffic to Opt Policy
    author: jli
    """

    def init(self):
        self.app_definition_type = self.drive_data['app_definition_type'][3]
        self.domain = self.drive_data['domain'][0]
        self.domain_name = "towords"
        self.domain_desc = "www.towords.com"
        self.port = self.drive_data['dns_name'][1]
        self.onlyTestTraffic = True
        self.policy = 'Optimization'
        self.tga['tgsess'].execute('ip route add default via %s dev eth0' % self.drive_data['internet_ip'][0])  # <redacted-ip>
        self.tgb['tgsess'].execute('ip route add default via %s dev eth1' % self.tb_para['SP2_LAN0'])

    def before(self):
        self.createAppDefinition()
        self.verifyAppDefinitionOnGMS()
        self.verifyAppDefinitionOnAppliance()
        self.configRoutePolicy()
        self.addLanRoutes()
        self.configOptPolicy()

    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep('Add opt policy on appliance %s ' % app)
            sess.execute('opt-map map1 10 match matchstr either_dns:%s' % self.domain)
            sess.execute('opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable')
        time.sleep(3)

    def after(self):
        self.deleteLanRoutes()
        deleteOptPolicies(self.spsessions[0])
        deleteOptPolicies(self.spsessions[1])

    def test_AVCAppDefinitionTrafficToDomainNameOptPolicy(self):
        self.systemVxoaAvcAppDefinitionTemp()
