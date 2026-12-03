import pytest
import time
from tabnanny import verbose

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_012_enable_ra_on_vlan_intf
]
class Test012EnableRaOnVlanIntf(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78632: Enable RA on VLAN interface.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Enable RA on the IPv6 configured vlan interfaces (lan0.100).
        2. Verify that RA process running.
        3. Verify the Radvd Configuration file has RA configuration details for vlan interface.
        4. Verify the Appliance is sending RA Messages host on via vlan interfaces.
    """

    def init(self):
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]
        self.vlan_id = 100
        self.vlan_intf = self.ra_intf1 + '.' + str(self.vlan_id)
        self.tg_vlan_intf = 'eth1.' + str(self.vlan_id)
        self.ra_conf['self'] = self.vlan_intf

    def test_012_enable_ra_on_vlan_intf(self):
        self.config_vlan_on_tg(self.vlan_id)
        self.add_sub_interface(self.spb, self.ra_intf1, self.ipv6_addr_sub_intf[0].split('/')[0],
                               vlan=str(self.vlan_id), mask='64', wanNexthop="::")
        self.config_ra(self.spb, self.ra_intf1, vlan=self.vlan_id, managed_flag=self.ra_conf['managedflag'],
                       other_flag=self.ra_conf['otherconfigflag'], link_mtu=self.ra_conf['linkmtu'],
                       max_interval=self.ra_conf['maxinterval'], min_interval=self.ra_conf['mininterval'],
                       hop_limit=self.ra_conf['hoplimit'], rtr_pref=self.ra_conf['routerpreference'],
                       rtr_def_lifetime=self.ra_conf['routerdeflifetime'],
                       reachable_time=self.ra_conf['reachabletime'],
                       retrans_timer=self.ra_conf['retranstimer'], prefix_options=self.ra_conf['prefix_id'])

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
            self.restore_deployment_using_rest(self.spb, self.spb_init_org_deployment)
            time.sleep(30)
            self.unconfig_vlan_on_tg(self.vlan_id)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

