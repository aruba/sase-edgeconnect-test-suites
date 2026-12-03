import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.cli.configurationcli import *
from api.common.vrcli import *
from configparser import ConfigParser
import os, sys


pytestmark = [
    pytest.mark.systemtest_vxoa_vrf_ipv6_slaac,
    pytest.mark.test_zzz_vrf_ipv6_slaac_teardown
]
class TestZzzVrfIpv6SlaacTeardown(SystemVxoaVrfIPv6SlaacTemp, TestCase):
    """
    VXOA-75113: Deployment with SLAAC: Teardown

    Supported Version: <redacted-ip>+
    Category/group: ROUTING
    Feature: IPv6 SLAAC
    author: npadala

    steps:
        1. Remove DHCPv4, DHCPv6 & SLAAC configuration on VR1 & restore original config.
        2. Remove DHCPv4, DHCPv6 & SLAAC configuration on wanem & restore original config.
        3. Delete segments and disable segmentation.

    """

    def setUp(self):
        self.base_init()
        self.base_vrfs = self.drive_data['dep_vrfs']
        self.base_zones = self.drive_data['dep_zones']
        self.wanem_sess = createWanemCliSession(0)
        self.vr_names = self.drive_data['vrs']
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.wanem_name = self.wanem_sess.session['name']
        self.wanem_mgmt_addr = self.wanem_sess.session['mgmt_addr']
        self.wanem_login = self.wanem_sess.session['login']
        self.wanem_passwd = self.wanem_sess.session['password']

    def test_zzz_vrf_ipv6_slaac_teardown(self):
        config = ConfigParser()
        config.read(os.path.dirname(os.path.abspath(__file__)) + '/setup_and_teardown_conf.cfg')
        
        self.step.genStep("Restore original config on %s" % self.vr_names[0])
        vr1_teardown = config['teardown']['vr1_teardown']
        self.step.genInfo("Teardown commands for %s are: %s" % (self.vr_names[0], vr1_teardown))
        for cmd in vr1_teardown.split('\n'):
            self.vrs[0]['vr_sess'].execute(cmd)

        self.step.genStep("Restore original config on %s" % self.vr_names[1])
        vr2_teardown = config['teardown']['vr2_teardown']
        self.step.genInfo("Teardown commands for %s are: %s" % (self.vr_names[1], vr2_teardown))
        for cmd in vr2_teardown.split('\n'):
            self.vrs[1]['vr_sess'].execute(cmd)
        
        self.step.genStep("Stop dhcpd, dhcpd6b and radvd services on %s" % self.wanem_name)
        self.wanem_sess.execute("systemctl stop dhcpd")
        self.wanem_sess.execute("systemctl stop dhcpd6b")
        self.wanem_sess.execute("systemctl stop radvd")

        self.step.genStep("Restore original dhcpd.conf, dhcpd6.conf and radvd.conf on %s using backup files" % self.wanem_name)
        self.wanem_sess.execute("mv -f /etc/dhcp/dhcpd.conf.bak /etc/dhcp/dhcpd.conf")
        self.wanem_sess.execute("mv -f /etc/dhcp/dhcpd6.conf.bak /etc/dhcp/dhcpd6.conf")
        self.wanem_sess.execute("mv -f /etc/radvd.conf.bak /etc/radvd.conf")

        self.step.genStep("Restore original config on %s" % self.wanem_name)
        wanem_teardown = config['teardown']['wanem_teardown']
        self.step.genInfo("Teardown commands for %s are: %s" % (self.wanem_name, wanem_teardown))
        for cmd in wanem_teardown.split('\n'):
            self.wanem_sess.execute(cmd)

        self.delete_segments()
        self.disable_vrf()

    def tearDown(self):
        pass