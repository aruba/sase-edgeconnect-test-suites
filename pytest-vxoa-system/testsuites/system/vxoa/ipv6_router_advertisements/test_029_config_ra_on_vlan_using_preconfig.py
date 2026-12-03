import pytest
import os.path
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_029_config_ra_on_vlan_using_preconfig
]
class Test029ConfigRaOnVlanUsingPreconfig(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78717: Pre-configuration - Enable RA on IPv6 VLAN interface ( lan0.100)

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Enable RA on the IPv6 configured vlan interface (lan0.100) using preconfiguration.
        2. Verify that RA process started and Appliance sending RA Message to Host.

    Note: RA configuration in test29Yaml and self.ra_conf should be same.
    Using test29Yaml file to configure RA & using self.ra_conf to verify the configuration.
    """

    def init(self):
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]
        self.vlan_id = 100
        self.vlan_intf = self.ra_intf1 + '.' + str(self.vlan_id)
        self.tg_vlan_intf = 'eth1.' + str(self.vlan_id)
        self.ra_conf['self'] = self.vlan_intf
        self.temp_file_path = self.output_file_path = os.path.dirname(os.path.abspath(__file__))
        self.temp_file = 'test29Yaml'
        self.output_file = 'output.yaml'
        self.preconfig_res = None
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for app in appliances:
            if app['hostName'] == self.spb['name']:
                self.app_info = [app['serial'].replace("-", ''), app['id']]
                break

    def test_029_config_ra_on_vlan_using_preconfig(self):
        self.config_vlan_on_tg(self.vlan_id)
        self.step.genInfo("Appliance details to apply preconfig: %s" % self.app_info)
        self.step.genStep("Encode '%s' template file with natMode as blank" % self.temp_file)
        self.encode_preconfig_data(self.temp_file_path, self.temp_file, self.output_file_path, self.output_file)

        self.step.genStep("Create Template file in Orch.")
        f = open(os.path.join(self.output_file_path, self.output_file), 'r')
        self.config_data = f.read().split(',')[1]

        # data to post for precofiguration
        data = {
            "name": "test_29_ra_preconfig",
            "serialNum": self.app_info[0],  # should be appliance serial num
            "tag": "",
            "comment": "",
            "autoApply": False,
            "configData": self.config_data
        }
        self.step.genStep("Post pre configuration data")
        self.preconfig_res = postGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION, data)
        self.step.genStep("Apply preconfiguration to already approved appliance")
        postGmsRestSession(
            GmsRestURL.GMS_PRECONFIGURATION_APPLY_TEMPLATE % (self.preconfig_res["id"], self.app_info[1]), {})
        self.step.genStep("Verify the status of preconfiguration after 20 sec:")
        time.sleep(20)
        status = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfig_res["id"])[
            "completionstatus"]
        assert_true(status)
        time.sleep(60)
        assert_true(self.is_radvd_service_running(self.spb_sess),
                    'radvd service is not running on %s.' % self.spb['name'])

        self.verify_cli_sh_rtadv(self.spb_sess, self.vlan_intf, self.ra_conf)
        self.verify_radvd_file(self.spb_sess, self.vlan_intf, self.ra_conf)
        self.step.genStep("Verify appliance sending RA Message to TGs %s." % self.tg_names[0])
        self.verify_pattern_on_tg_tcpdump(self.tgs[0], self.patterns, tg_intf=self.tg_vlan_intf)
        #self.verify_tg_ipv6_prefix(self.tgs[0], self.exp_prefixes, tg_intf=self.tg_vlan_intf)

    def config_vlan_on_tg(self, vlan_id=100):
        self.tgs[0]["tgsess"].execute("ip link add link eth1 name eth1.%d type vlan id %d" % (vlan_id, vlan_id))
        self.tgs[0]["tgsess"].execute("ifconfig eth1.%s %s.%d.20 netmask 255.255.255.0" %
                                      (vlan_id, '.'.join(self.spb_lan0_ip.split('.')[:2]), vlan_id))

    def unconfig_vlan_on_tg(self, vlan_id=100):
        self.tgs[0]["tgsess"].execute("ip link del eth1.%d" % vlan_id)

    def cleanup(self):
        try:
            if self.preconfig_res:
                # Delete pre configuration.
                self.step.genStep("Remove added pre config")
                deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfig_res["id"])
            self.restore_deployment_using_rest(self.spb, self.spb_init_org_deployment)
            time.sleep(30)
            self.unconfig_vlan_on_tg(self.vlan_id)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



