import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_definition,
    pytest.mark.test_avc_app_definition_traffic_to_address_map_opt_policy,
    pytest.mark.skip()
]
class TestAVCAppDefinitionTrafficToAddressMapOptPolicy(SystemVxoaAvcAppDefinitionTemp,TestCase):
    """
    VXOA-30550: AVC_App Definition_address_map_Traffic to Opt Policy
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
        self.policy = 'Optimization'
        self.tga['tgsess'].execute('ip route add default via %s dev eth0' % self.drive_data['internet_ip'][0])  # <redacted-ip>
        self.tgb['tgsess'].execute('ip route add default via %s dev eth1' % self.tb_para['SP2_LAN0'])

    def before(self):
        self.setBoostBandwidth('4000')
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
        self.configOptPolicy()

    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep('Add opt policy on appliance %s ' % app)
            sess.execute('opt-map map1 10 match matchstr either_service:%s' % self.address_map_name)
            sess.execute('opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable')
        time.sleep(3)

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr either_service:%s' % self.address_map_name)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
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

        deleteOptPolicies(self.spsessions[0])
        deleteOptPolicies(self.spsessions[1])

    def test_AVCAppDefinitionTrafficToAddressMapOptPolicy(self):
        self.systemVxoaAvcAppDefinitionTemp()
