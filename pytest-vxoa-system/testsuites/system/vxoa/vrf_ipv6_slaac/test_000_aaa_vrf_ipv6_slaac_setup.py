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
    pytest.mark.test_000_aaa_vrf_ipv6_slaac_setup
]
class Test000AaaVrfIpv6SlaacSetup(SystemVxoaVrfIPv6SlaacTemp, TestCase):
    """
    VXOA-75078: Deployment with SLAAC: Setup

    Supported Version: <redacted-ip>+
    Category/group: ROUTING
    Feature: IPv6 SLAAC
    author: npadala

    steps:
        1. Setup VR1 with DHCPv4, DHCPv6 & SLAAC configuration.
        2. Setup wanem with DHCPv4, DHCPv6 & SLAAC configuration.
        3. Remove the default Overaly Association then delete overlay.
        4. Enable segmentation.
        5. Apply non-default segments on deployment.

    """

    def setUp(self):
        self.base_init()
        self.wanem_sess = createWanemCliSession(0)
        self.base_vrfs = self.drive_data['dep_vrfs']
        self.base_zones = self.drive_data['dep_zones']
        self.vr_names = self.drive_data['vrs']
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.wanem_name = self.wanem_sess.session['name']
        self.wanem_mgmt_addr = self.wanem_sess.session['mgmt_addr']
        self.wanem_login = self.wanem_sess.session['login']
        self.wanem_passwd = self.wanem_sess.session['password']

    def test_000_aaa_vrf_ipv6_slaac_setup(self):
        config = ConfigParser()
        config.read(os.path.dirname(os.path.abspath(__file__)) + '/setup_and_teardown_conf.cfg')
        
        self.step.genStep("Setup %s" % self.vr_names[0])
        vr1_setup = config['setup']['vr1_setup']
        self.step.genInfo("Setup commands for %s are: %s" % (self.vr_names[0], vr1_setup))
        for cmd in vr1_setup.split('\n'):
            self.vrs[0]['vr_sess'].execute(cmd)

        self.step.genStep("Setup %s" % self.vr_names[1])
        vr2_setup = config['setup']['vr2_setup']
        self.step.genInfo("Setup commands for %s are: %s" % (self.vr_names[1], vr2_setup))
        for cmd in vr2_setup.split('\n'):
            self.vrs[1]['vr_sess'].execute(cmd)
        
        self.step.genStep("Setup %s" % self.wanem_name)
        wanem_setup = config['setup']['wanem_setup']
        self.step.genInfo("Setup commands for %s are: %s" % (self.wanem_name, wanem_setup))
        for cmd in wanem_setup.split('\n'):
            self.wanem_sess.execute(cmd)
        
        self.step.genStep("Stop dhcpd, dhcpd6 and radvd services on %s" % self.wanem_name)
        self.wanem_sess.execute("systemctl stop dhcpd")
        self.wanem_sess.execute("systemctl stop dhcpd6")
        self.wanem_sess.execute("systemctl stop radvd")

        self.step.genStep("Backup dhcpd.conf, dhcpd6.conf and radvd.conf on %s with .bak extention appended to the same file name" % self.wanem_name)
        self.wanem_sess.execute("mv -f /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.bak")
        self.wanem_sess.execute("mv -f /etc/dhcp/dhcpd6.conf /etc/dhcp/dhcpd6.conf.bak")
        self.wanem_sess.execute("mv -f /etc/radvd.conf /etc/radvd.conf.bak")

        file_path = os.path.dirname(sys.modules[self.__class__.__module__].__file__)
        from_file = "%s/setup_wanem_dhcpd.conf" % file_path
        to_file = "/etc/dhcp/dhcpd.conf"

        self.step.genStep("Copy file %s to %s as %s" % (from_file, self.wanem_name, to_file))
        cmd1 = "sshpass -p %s scp -r %s %s@%s:%s" % (self.wanem_passwd, from_file, self.wanem_login, self.wanem_mgmt_addr, to_file)
        exit_status1 = os.system(cmd1)
        if exit_status1:  # Non-zero exit status means copying has failed
            logger.error("Copying file %s to %s as %s failed" % (from_file, self.wanem_name, to_file))
            logger.error("Exit code: %s" % os.WEXITSTATUS(exit_status1))
            sys.exit(1)

        from_file = "%s/setup_wanem_dhcpd6.conf" % file_path
        to_file = "/etc/dhcp/dhcpd6.conf"

        self.step.genStep("Copy file %s to %s as %s" % (from_file, self.wanem_name, to_file))
        cmd2 = "sshpass -p %s scp -r %s %s@%s:%s" % (self.wanem_passwd, from_file, self.wanem_login, self.wanem_mgmt_addr, to_file)
        exit_status2 = os.system(cmd2)
        if exit_status2:  # Non-zero exit status means copying has failed
            logger.error("Copying file %s to %s as %s failed" % (from_file, self.wanem_name, to_file))
            logger.error("Exit code: %s" % os.WEXITSTATUS(exit_status2))
            sys.exit(1)

        from_file = "%s/setup_wanem_radvd.conf" % file_path
        to_file = "/etc/radvd.conf"

        self.step.genStep("Copy file %s to %s as %s" % (from_file, self.wanem_name, to_file))
        cmd3 = "sshpass -p %s scp -r %s %s@%s:%s" % (self.wanem_passwd, from_file, self.wanem_login, self.wanem_mgmt_addr, to_file)
        exit_status3 = os.system(cmd3)
        if exit_status3:  # Non-zero exit status means copying has failed
            logger.error("Copying file %s to %s as %s failed" % (from_file, self.wanem_name, to_file))
            logger.error("Exit code: %s" % os.WEXITSTATUS(exit_status3))
            sys.exit(1)

        self.step.genStep("Start dhcpd, dhcpd6 and radvd services on %s" % self.wanem_name)
        self.wanem_sess.execute("systemctl start dhcpd")
        dhcpd_status = self.wanem_sess.execute("systemctl status dhcpd")
        self.step.genInfo("dhcpd status on %s is: %s" % (dhcpd_status, self.wanem_name))
        if "Active: active (running)" not in dhcpd_status:
            logger.error("Failed to start dhcpd on %s" % self.wanem_name)
            sys.exit(1)

        self.wanem_sess.execute("systemctl start dhcpd6")
        dhcpd6_status = self.wanem_sess.execute("systemctl status dhcpd6")
        self.step.genInfo("dhcpd6 status on %s is: %s" % (dhcpd6_status, self.wanem_name))
        if "Active: active (running)" not in dhcpd6_status:
            logger.error("Failed to start dhcpd6 on %s" % self.wanem_name)
            sys.exit(1)

        self.wanem_sess.execute("systemctl start radvd")
        radvd_status = self.wanem_sess.execute("systemctl status radvd")
        self.step.genInfo("radvd status on %s is: %s" % (radvd_status, self.wanem_name))
        if "Active: active (running)" not in radvd_status:
            logger.error("Failed to start radvd on %s" % self.wanem_name)
            sys.exit(1)

        self.add_segments(self.all_segments[1:])
        segments = self.get_segments()
        self.step.genInfo("Available segments: %s" % segments)
        assert_true(all(seg in [seg_details['name'] for seg_details in segments] for seg in self.all_segments),
                    "Unable to find added segment")
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sps[0], interfaces=self.drive_data['ecva_interfaces'],
                                           labels=self.drive_data['ecva_labels'], vrfs=self.drive_data['ecva_vrfs'])
        self.update_deployment_profile_vrf(self.sps[1], interfaces=self.drive_data['ecvb_interfaces'],
                                           labels=self.drive_data['ecvb_labels'], vrfs=self.drive_data['ecvb_vrfs'])

    def tearDown(self):
        try:
            self.step.genInfo("Closing the SP sessions")
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep('Close wanem.')
            closeWanemCliSession(self.wanem_sess)
            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)