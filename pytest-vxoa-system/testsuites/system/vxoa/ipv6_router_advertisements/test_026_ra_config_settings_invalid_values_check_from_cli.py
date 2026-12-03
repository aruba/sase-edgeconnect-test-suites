import pytest
import random

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from conftest import assert_equal


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_026_ra_config_settings_invalid_values_check_from_cli
]
class Test026RaConfigSettingsInvalidValuesCheckFromCli(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78646: RA Configuration Setting Tab invalid Values.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Enable RA on the IPv6 configured lan interface (lan0).
        2. Set invalid values for RA options from CLI and verify error messages.
        3. Verify that RA process started and Appliance sending RA Message to Host.
        4. Verify radvd conf file.
    """

    def init(self):
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]

    def test_026_ra_config_settings_invalid_values_check_from_cli(self):
        self.config_ra(self.sps[0], self.ra_intf1, managed_flag=self.ra_conf['managedflag'],
                       other_flag=self.ra_conf['otherconfigflag'], link_mtu=self.ra_conf['linkmtu'],
                       max_interval=self.ra_conf['maxinterval'], min_interval=self.ra_conf['mininterval'],
                       hop_limit=self.ra_conf['hoplimit'], rtr_pref=self.ra_conf['routerpreference'],
                       rtr_def_lifetime=self.ra_conf['routerdeflifetime'], reachable_time=self.ra_conf['reachabletime'],
                       retrans_timer=self.ra_conf['retranstimer'], prefix_options=self.ra_conf['prefix_id'])

        self.spb_sess.execute('conf t')
        invalid_vals = ['-1', 'invalid_text']
        for val in invalid_vals:
            try:
                float(val)
                flag = True
            except ValueError:
                flag = False
            self.step.genStep("Set invalid value %s for all RA option link-mtu form CLI." % val)
            cli_res = self.spb_sess.execute('rtadv %s link-mtu %s' % (self.ra_intf1, val))
            if flag:
                exp_err_msg = self.drive_data['link_mtu_err_msg'][0]
            else:
                exp_err_msg = self.drive_data['ra_option_err_msg_text'][0]
            act_err_msg = cli_res.split('\r\n')[-1]
            self.step.genInfo("Expected err msg: %s, actual err msg: %s" % (exp_err_msg, act_err_msg))
            assert_equal(act_err_msg, exp_err_msg,"After setting invalid value for MTU "
                                                  "expected err msg: %s, actual err msg: %s" % (exp_err_msg, act_err_msg))

            self.step.genStep("Set invalid value %s for all RA option max-interval form CLI." % val)
            cli_res = self.spb_sess.execute('rtadv %s max-interval %s' % (self.ra_intf1, val))
            if flag:
                exp_err_msg = self.drive_data['max_interval_err_msg'][0]
            else:
                exp_err_msg = self.drive_data['ra_option_err_msg_text'][0]
            act_err_msg = cli_res.split('\r\n')[-1]
            self.step.genInfo("Expected err msg: %s, actual err msg: %s" % (exp_err_msg, act_err_msg))
            assert_equal(act_err_msg, exp_err_msg,"After setting invalid value for max-interval "
                                                    "expected err msg: %s, actual err msg: %s" % (exp_err_msg, act_err_msg))

            self.step.genStep("Set invalid value %s for all RA option min-interval form CLI." % val)
            cli_res = self.spb_sess.execute('rtadv %s min-interval %s' % (self.ra_intf1, val))
            if flag:
                exp_err_msg = self.drive_data['min_interval_err_msg'][0]
            else:
                exp_err_msg = self.drive_data['ra_option_err_msg_text'][0]
            act_err_msg = cli_res.split('\r\n')[-1]
            self.step.genInfo("Expected err msg: %s, actual err msg: %s" % (exp_err_msg, act_err_msg))
            assert_equal(act_err_msg, exp_err_msg,"After setting invalid value for min-interval "
                                                    "expected err msg: %s, actual err msg: %s" % (exp_err_msg, act_err_msg))

            self.step.genStep("Set invalid value %s for all RA option cur-hop-limit form CLI." % val)
            cli_res = self.spb_sess.execute('rtadv %s cur-hop-limit %s' % (self.ra_intf1, val))
            exp_err_msg = self.drive_data['cur_hop_limit_err_msg'][0]
            act_err_msg = cli_res.split('\r\n')[-1]
            self.step.genInfo("Expected err msg: %s, actual err msg: %s" % (exp_err_msg, act_err_msg))
            assert_equal(act_err_msg, exp_err_msg,"After setting invalid value for cur-hop-limit "
                                                    "expected err msg: %s, actual err msg: %s" % (exp_err_msg, act_err_msg))

            self.step.genStep("Set invalid value %s for all RA option default-lifetime form CLI." % val)
            cli_res = self.spb_sess.execute('rtadv %s default-lifetime %s' % (self.ra_intf1, val))
            if flag:
                exp_err_msg = self.drive_data['router_lifetime_err_msg'][0]
            else:
                exp_err_msg = self.drive_data['ra_option_err_msg_text'][0]
            act_err_msg = cli_res.split('\r\n')[-1]
            self.step.genInfo("Expected err msg: %s, actual err msg: %s" % (exp_err_msg, act_err_msg))
            assert_equal(act_err_msg, exp_err_msg,"After setting invalid value for default-lifetime "
                                                    "expected err msg: %s, actual err msg: %s" % (exp_err_msg, act_err_msg))

            self.step.genStep("Set invalid value %s for all RA option reachable-time form CLI." % val)
            cli_res = self.spb_sess.execute('rtadv %s reachable-time %s' % (self.ra_intf1, val))
            if flag:
                exp_err_msg = self.drive_data['reachable_time_err_msg'][0]
            else:
                exp_err_msg = self.drive_data['ra_option_err_msg_text'][0]
            act_err_msg = cli_res.split('\r\n')[-1]
            self.step.genInfo("Expected err msg: %s, actual err msg: %s" % (exp_err_msg, act_err_msg))
            assert_equal(act_err_msg, exp_err_msg,"After setting invalid value for reachable-time "
                                                    "expected err msg: %s, actual err msg: %s" % (exp_err_msg, act_err_msg))

            self.step.genStep("Set invalid value %s for all RA option retrans-timer form CLI." % val)
            cli_res = self.spb_sess.execute('rtadv %s retrans-timer %s' % (self.ra_intf1, val))
            exp_err_msg = self.drive_data['retrans_timer_err_msg'][0]
            act_err_msg = cli_res.split('\r\n')[-1]
            self.step.genInfo("Expected err msg: %s, actual err msg: %s" % (exp_err_msg, act_err_msg))
            assert_equal(act_err_msg, exp_err_msg,"After setting invalid value for retrans-timer "
                                                    "expected err msg: %s, actual err msg: %s" % (exp_err_msg, act_err_msg))

            self.step.genStep("Set invalid value %s for all RA option prefix-id 1 preferred-lifetime form CLI." % val)
            cli_res = self.spb_sess.execute('rtadv %s prefix-id 1 preferred-lifetime %s' % (self.ra_intf1, val))
            exp_err_msg = self.drive_data['prefix_prfrd_lifetime_err_msg'][0]
            act_err_msg = cli_res.split('\r\n')[-1]
            self.step.genInfo("Expected err msg: %s, actual err msg: %s" % (exp_err_msg, act_err_msg))
            assert_equal(act_err_msg, exp_err_msg,"After setting invalid value for prefix-id 1 preferred-lifetime "
                                                    "expected err msg: %s, actual err msg: %s" % (exp_err_msg, act_err_msg))

            self.step.genStep("Set invalid value %s for all RA option prefix-id 1 valid-lifetime form CLI." % val)
            cli_res = self.spb_sess.execute('rtadv %s prefix-id 1 valid-lifetime %s' % (self.ra_intf1, val))
            exp_err_msg = self.drive_data['prefix_valid_lifetime_err_msg'][0]
            act_err_msg = cli_res.split('\r\n')[-1]
            self.step.genInfo("Expected err msg: %s, actual err msg: %s" % (exp_err_msg, act_err_msg))
            assert_equal(act_err_msg, exp_err_msg,"After setting invalid value for prefix-id 1 valid-lifetime "
                                                    "expected err msg: %s, actual err msg: %s" % (exp_err_msg, act_err_msg))

        self.spb_sess.execute('write memory')
        self.spb_sess.execute('exit')

        self.step.genStep('Verify radvd conf file, radvd service and RA messages to host after changing prefix options'
                          ' from CLI.')
        self.patterns = self.parse_exp_tcpdump_pattern_from_ra_config(self.ra_conf)
        self.exp_prefixes = [x['prefix'] for x in self.ra_conf['prefix_id'].values()]

        assert_true(self.is_radvd_service_running(self.spb_sess),
                    'radvd service is not running on %s.' % self.sps[0]['name'])
        self.verify_cli_sh_rtadv(self.spb_sess, self.ra_intf1, self.ra_conf)
        self.verify_radvd_file(self.spb_sess, self.ra_intf1, self.ra_conf)
        self.step.genStep("Verify appliance sending RA Message to Host")
        self.verify_pattern_on_tg_tcpdump(self.tgs[0], self.patterns)
        #self.verify_tg_ipv6_prefix(self.tgs[0], self.exp_prefixes)

    def cleanup(self):
        try:
            self.restore_deployment_using_rest(self.spb, self.spb_init_org_deployment)
            time.sleep(30)
            self.remove_tg_ip_based_on_ra_prefix(self.tgs[0], self.exp_prefixes)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
