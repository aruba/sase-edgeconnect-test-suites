import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_definition,
    pytest.mark.test_avc_app_definition_traffic_to_address_map_acl_policy,
    pytest.mark.skip()
]
class TestAVCAppDefinitionTrafficToAddressMapAclPolicy(SystemVxoaAvcAppDefinitionTemp,TestCase):
    """
    VXOA-30551: AVC_App Definition_address_map_Traffic to ACL Policy
    author: jli
    """

    def init(self):
        self.app_definition_type = self.drive_data['app_definition_type'][4]
        self.ip_start = '.'.join(re.split(r'\.', self.dns_name_ip)[0:2]) + '.0.0'
        self.ip_end = '.'.join(re.split(r'\.', self.dns_name_ip)[0:2]) + '.255.255'
        self.address_map_name = "towords"
        self.address_map_desc = "towords_desc"
        self.country = "China"
        self.country_code = "CN"
        self.org = "towords.ld"
        self.port = self.drive_data['dns_name'][1]
        self.onlyTestTraffic = True
        self.tga['tgsess'].execute('ip route add default via %s dev eth0' % self.drive_data['internet_ip'][0])  # <redacted-ip>
        self.tgb['tgsess'].execute('ip route add default via %s dev eth1' % self.tb_para['SP2_LAN0'])

    def before(self):
        self.configACLPolicy()
        self.createAppDefinition()
        self.verifyAppDefinitionOnGMS()
        self.verifyAppDefinitionOnAppliance()

        self.step.genStep("Disable the application definition 'https'.")
        self.port = 443
        self.protocol = 6
        self.protocol_desc = "disable_https"
        port_protocol_data = {
            "port": self.port,
            "protocol": self.protocol,
            "name": "https",
            "description": self.protocol_desc,
            "priority": 50,
            "disabled": True
        }
        postGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (self.port, self.protocol), port_protocol_data)

        self.verifyPortProtocolOnGMS()
        self.CheckDisableAppDefinitionOnAppliance()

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
            sess.execute('access-list %s 10 permit matchstr either_service:%s' % (self.acl_name, self.address_map_name))
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
        time.sleep(3)

    def after(self):
        self.deleteLanRoutes()
        self.step.genStep("Restore the application definition 'https'.")
        port_protocol_data = {
            "port": 443,
            "protocol": 6,
            "name": "https",
            "description": "",
            "priority": 50,
            "disabled": False
        }
        postGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (self.port, self.protocol), port_protocol_data)

        self.deleteAllACLPolicies()

    def test_AVCAppDefinitionTrafficToAddressMapAclPolicy(self):
        self.systemVxoaAvcAppDefinitionTemp()
