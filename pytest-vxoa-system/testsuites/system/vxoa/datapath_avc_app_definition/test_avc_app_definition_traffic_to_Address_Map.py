import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_definition,
    pytest.mark.test_avc_app_definition_traffic_to_address_map,
    pytest.mark.skip()
]
class TestAVCAppDefinitionTrafficToAddressMap(SystemVxoaAvcAppDefinitionTemp,TestCase):
    """
    VXOA-30422: AVC_App Definition_Address Map_Create, Change, Disable, Delete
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
        self.tga['tgsess'].execute('ip route add default via %s dev eth0' % self.drive_data['internet_ip'][0])  # <redacted-ip>
        self.tgb['tgsess'].execute('ip route add default via %s dev eth1' % self.tb_para['SP2_LAN0'])

    def before(self):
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
            sess.execute('route-map map1 10 match matchstr either_service:%s' % self.address_map_name)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def changeAppDefinition(self):
        self.step.genStep("Change the optional field for Adress Map like name, notes...")
        self.app_definition_type = self.drive_data['app_definition_type'][4]
        self.address_map_name = "towords_change"
        self.address_map_desc = "towords_desc_change"
        self.country = "China"
        self.country_code = "CN"
        self.org = "towords.ld"
        self.port = self.drive_data['dns_name'][1]

        ipIntelligenceConfig = {
            "ip_start": self.iptoint(self.ip_start),
            "ip_end": self.iptoint(self.ip_end),
            "name": self.address_map_name,
            "description": self.address_map_desc,
            "priority": 25,
            "country": self.country,
            "country_code": self.country_code,
            "org": self.org
        }

        postGmsRestSession(GmsRestURL.APP_DEFINITION_ADDRESS_MAP_POST % (self.iptoint(self.ip_start), self.iptoint(self.ip_end)), ipIntelligenceConfig)

        self.step.genInfo("Check the optional field for Adress Map like name, notes...")
        self.verifyAppDefinitionOnGMS()
        self.verifyAppDefinitionOnAppliance()

        self.configRoutePolicy()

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

    def test_AVCAppDefinitionTrafficToAddressMap(self):
        self.systemVxoaAvcAppDefinitionTemp()
