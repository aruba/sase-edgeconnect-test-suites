import pytest
import random
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_023_config_ra_options_from_cli
]
class Test023ConfigRaOptionsFromCli(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78643: Configuration of RA Options from appliance CLI.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Enable RA on the IPv6 configured lan interface (lan0).
        2. Configure RA Options from CLI.
        3. Verify that RA process started and Appliance sending RA Message with options configured from CLI to Host.
        4. Verify radvd conf file.
    """

    def init(self):
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]

    def test_023_config_ra_options_from_cli(self):
        self.step.genStep("Config RA using CLI.")
        cmds = ['rtadv %s enable' % self.ra_intf1,
                'no rtadv %s set-managed-flag' % self.ra_intf1,
                'rtadv %s set-other-config-flag' % self.ra_intf1,
                'rtadv %s link-mtu %s' % (self.ra_intf1, self.ra_conf['linkmtu']),
                'rtadv %s max-interval %s' % (self.ra_intf1, self.ra_conf['maxinterval']),
                'rtadv %s min-interval %s' % (self.ra_intf1, self.ra_conf['mininterval']),
                'rtadv %s cur-hop-limit %s' % (self.ra_intf1, self.ra_conf['hoplimit']),
                'rtadv %s default-preference %s' % (self.ra_intf1, self.ra_conf['routerpreference']),
                'rtadv %s default-lifetime %s' % (self.ra_intf1, self.ra_conf['routerdeflifetime']),
                'rtadv %s reachable-time %s' % (self.ra_intf1, self.ra_conf['reachabletime']),
                'rtadv %s retrans-timer %s' % (self.ra_intf1, self.ra_conf['retranstimer'])]

        self.spb_sess.execute('conf t')
        for cmd in cmds:
            self.spb_sess.execute(cmd)

        self.spb_sess.execute('write memory')
        self.spb_sess.execute('exit')
        time.sleep(30)
        self.step.genStep('Verify radvd conf file, radvd service and RA messages to host after changing prefix options'
                          ' from CLI.')
        # Delete prefix_id from ra_conf as it is not used in this test case
        del self.ra_conf['prefix_id']
        self.patterns = self.parse_exp_tcpdump_pattern_from_ra_config(self.ra_conf)

        assert_true(self.is_radvd_service_running(self.spb_sess),
                    'radvd service is not running on %s.' % self.sps[0]['name'])
        self.verify_cli_sh_rtadv(self.spb_sess, self.ra_intf1, self.ra_conf)
        self.verify_radvd_file(self.spb_sess, self.ra_intf1, self.ra_conf)
        self.step.genStep("Verify appliance sending RA Message to Host")
        self.verify_pattern_on_tg_tcpdump(self.tgs[0], self.patterns)

    def cleanup(self):
        try:
            self.restore_deployment_using_rest(self.spb, self.spb_init_org_deployment)
            time.sleep(30)
            self.remove_tg_ip_based_on_ra_prefix(self.tgs[0], self.exp_prefixes)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
