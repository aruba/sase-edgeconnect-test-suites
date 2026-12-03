import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_ping_bridge,
    pytest.mark.test_TE_790_VXOA_54699
]
class TestTE790VXOA54699(SystemVxoaIPSLABridgeTemp,TestCase):
    """
    VXOA-60371: TE-790 VXOA-54699 IPSLA issue in Bridge mode on <redacted-ip> (VXOA-54699)
    author: rbaranwal
    """

    def init(self):
        self.mgr_ip_monitor1 = self.drive_data['mgr_ip_monitor'][0]
        self.mgr_ip_monitor2 = self.drive_data['mgr_ip_monitor'][1]
        self.opr_ip_monitor1 = self.drive_data['opr_ip_monitor'][0]
        self.opr_ip_monitor2 = self.drive_data['opr_ip_monitor'][1]
        self.dn_action = 'alarm'
        self.up_action = 'def-alarm'
        self.attributes_type = 'ip-monitor'

    def configureVlanOnWanem(self, wanem_sess, vlan_id, wanem_vlan_int, wanem_vlan_ip, sp_vlan_ip):
        self.step.genStep("Configure vlan %s for %s interface on wanem" % (vlan_id, wanem_vlan_int))
        wanem_sess.execute('sudo modprobe 8021q')
        wanem_sess.execute('lsmod | grep 8021q')
        wanem_sess.execute('sudo vconfig add %s %s' % (wanem_vlan_int, vlan_id))
        wanem_sess.execute('ifconfig %s.%s %s/24 up' % (wanem_vlan_int, vlan_id, wanem_vlan_ip))
        for ip in sp_vlan_ip:
            self.step.genStep("Add static route on Wanem")
            wanem_sess.execute('route add %s gw %s %s.%s' % (ip, wanem_vlan_ip, wanem_vlan_int, vlan_id))

    def removeVlanOnWanem(self, wanem_sess, vlan_id, wanem_vlan_int, wanem_vlan_ip, sp_vlan_ip):
        self.step.genStep("Remove static route on Wanem")
        wanem_sess.execute('route del %s gw %s %s.%s' % (sp_vlan_ip, wanem_vlan_ip, wanem_vlan_int, vlan_id))
        # tg.execute('ip route del <redacted-ip> via <redacted-ip> dev eth1.100')
        self.step.genStep("Remove vlan 100 for %s interface on TG" % wanem_vlan_int)
        wanem_sess.execute('sudo vconfig rem %s.%s' % (wanem_vlan_int, vlan_id))

    def deleteIPSLARule(self):
        sess = self.spsessions[0]
        for mgr_monitor, opr_monitor in [(self.mgr_ip_monitor1, self.opr_ip_monitor1), (self.mgr_ip_monitor2, self.opr_ip_monitor2)]:
            self.step.genStep('Delete IP SLA on appliance')
            sess.execute('no ip-tracking action %s' % self.dn_action)
            if self.attributes_type == 'tun-up':
                sess.execute('no ip-tracking action %s' % self.up_action)
            if self.up_action == 'UP_ACTION_tun-up_6':
                sess.execute('no ip-tracking action %s' % self.up_action)
            sess.execute('no ip-tracking manager %s' % mgr_monitor)
            sess.execute('no ip-tracking operation %s' % opr_monitor)
            time.sleep(10)

    def shutdownInterfaceForPing(self):
        self.step.genStep('Shut down interface on eth3 of wanem')
        interfaceDownCmd = 'ifdown eth3'
        self.step.genInfo(interfaceDownCmd)
        self.wanemsession.execute(interfaceDownCmd)

    def upInterfaceForPing(self):
            self.step.genStep('Up interface on eth3 of wanem')
            interfaceUpCmd = 'ifup eth3'
            self.step.genInfo(interfaceUpCmd)
            self.wanemsession.execute(interfaceUpCmd)

    def configureVlanOnAppliance(self, int, vlan_id, int_vlan_ip, next_hop_ip, label_id):
        cmds = ["no interface wan1 label %s" % label_id,
                "interface %s.%s ip address %s /24 nexthop %s" % (int, vlan_id, int_vlan_ip, next_hop_ip),
                "interface %s.%s outbound-max-bw 2000" % (int, vlan_id),
                "interface wan1.%s security-mode 0" % vlan_id,
                "interface wan1.%s label %s" % (vlan_id, label_id)
                ]
        for cmd in cmds:
            self.spsessions[0].execute(cmd)
        self.spsessions[0].execute("wr m")

    def test_TE_790_VXOA_54699(self):
        self.step.genStep("Configure Vlan on wanem")
        self.configureVlanOnWanem(self.wanemsession, self.drive_data["sp1_bvi1_vlan_id"][0], 'eth3', self.drive_data["wanem_eth3_ip"][0], [self.drive_data["SP1_bvi1_IP"][0]])
        self.configureVlanOnWanem(self.wanemsession, self.drive_data["sp1_bvi1_vlan_id"][1], 'eth3', self.drive_data["wanem_eth3_ip"][1], [self.drive_data["SP1_bvi1_IP"][1]])

        self.step.genInfo("Configure appliance bvi1 vlans.")
        self.configureVlanOnAppliance('bvi1', self.drive_data["sp1_bvi1_vlan_id"][0],
                                      self.drive_data["SP1_bvi1_IP"][0], self.drive_data["wanem_eth3_ip"][0], '2')
        self.configureVlanOnAppliance('bvi1', self.drive_data["sp1_bvi1_vlan_id"][1],
                                      self.drive_data["SP1_bvi1_IP"][1], self.drive_data["wanem_eth3_ip"][1], '3')
        self.step.genStep("Configure IPSLA rules with interface labels")
        cmds = ["ip-tracking manager %s attributes operation=%s;up-action=def-alarm;dn-action=alarm;interval=30" % (self.mgr_ip_monitor1, self.opr_ip_monitor1),
                "ip-tracking manager %s attributes operation=%s;up-action=def-alarm;dn-action=alarm;interval=30" % (self.mgr_ip_monitor2, self.opr_ip_monitor2),
                "ip-tracking operation %s attributes type=ip-monitor;ip-monitor-ip=%s;ka=1;sample-int=300;up-thresh=3;dn-thresh=30;loss-up-thresh=0;loss-dn-thresh=0;rtt-up-thresh=0;rtt-dn-thresh=0;port-label=2;metric-combination=metric-or" % (self.opr_ip_monitor1, self.drive_data["wanem_eth3_ip"][0]),
                "ip-tracking operation %s attributes type=ip-monitor;ip-monitor-ip=%s;ka=1;sample-int=300;up-thresh=3;dn-thresh=30;loss-up-thresh=0;loss-dn-thresh=0;rtt-up-thresh=0;rtt-dn-thresh=0;port-label=3;metric-combination=metric-or" % (self.opr_ip_monitor2, self.drive_data["wanem_eth3_ip"][1])
        ]
        for cmd in cmds:
            self.spsessions[0].execute(cmd)
        self.spsessions[0].execute("wr m")

        self.checkIPSLAStateUp()
        self.shutdownInterfaceForPing()
        time.sleep(60)
        self.checkIPSLAStateDown()
        self.upInterfaceForPing()
        self.checkIPSLAStateUp()
        self.step.genStep("Swap labels on interfaces and configure labels in IPSLA rule accordingly")
        cmds = ["interface wan1.%s label 3" % self.drive_data["sp1_bvi1_vlan_id"][0],
                "interface wan1.%s label 2" % self.drive_data["sp1_bvi1_vlan_id"][1],
                "ip-tracking operation %s attributes type=ip-monitor;ip-monitor-ip=%s;ka=1;sample-int=300;up-thresh=3;dn-thresh=30;loss-up-thresh=0;loss-dn-thresh=0;rtt-up-thresh=0;rtt-dn-thresh=0;port-label=3;metric-combination=metric-or" % (
                self.opr_ip_monitor1, self.drive_data["wanem_eth3_ip"][1]),
                "ip-tracking operation %s attributes type=ip-monitor;ip-monitor-ip=%s;ka=1;sample-int=300;up-thresh=3;dn-thresh=30;loss-up-thresh=0;loss-dn-thresh=0;rtt-up-thresh=0;rtt-dn-thresh=0;port-label=2;metric-combination=metric-or" % (
                self.opr_ip_monitor2, self.drive_data["wanem_eth3_ip"][0])
                ]
        for cmd in cmds:
            self.spsessions[0].execute(cmd)
        self.spsessions[0].execute("wr m")
        time.sleep(60)
        self.checkIPSLAStateUp()


    def tearDown_Case(self):
        self.removeVlanOnWanem(self.wanemsession, self.drive_data["sp1_bvi1_vlan_id"][0], 'eth3',
                                  self.drive_data["wanem_eth3_ip"][0], [self.drive_data["SP1_bvi1_IP"][0]])
        self.removeVlanOnWanem(self.wanemsession, self.drive_data["sp1_bvi1_vlan_id"][1], 'eth3',
                                  self.drive_data["wanem_eth3_ip"][1], [self.drive_data["SP1_bvi1_IP"][1]])
        cmds = ["no interface bvi1.%s" % self.drive_data["sp1_bvi1_vlan_id"][0],
                "no interface bvi1.%s" % self.drive_data["sp1_bvi1_vlan_id"][1],
                "interface wan1 label 2"]
        for cmd in cmds:
            self.spsessions[0].execute(cmd)
        self.spsessions[0].execute("wr m")
