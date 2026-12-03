import pytest
from api.common.gms_dependency import *
import json

pytestmark = [
    pytest.mark.gms_configuration_tunnelgroups_advanced,
    pytest.mark.test_tunnelgroups_advanced_change_wan1ip
]
class TestTunnelGroupsAdvancedChangeWAN1IP(unittest.TestCase):
    """
    sel-1036:Change WAN1 IP
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.report = TunnelgroupsTab()
        self.page = TunnelgroupsTab(False)
        self.tree = DynaTree()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        self.gmsrest = GmsRest()
        self.hostnames = [x['hostName'].upper() for x in getGmsRestSession(GmsRestURL.APPLIANCE)]
        self.nexthop = self.drive_data['appliance_d_lan0_1'][0]
        self.ip1 = self.drive_data['appliance_d_lan0_1'][1]
        self.ip2 = self.drive_data['appliance_d_lan0_1'][2]
        
    def __changesWAN1IP(self, ip):
        self.step.genStep('Configure appliance D with WAN1 IP: %s' % ip)
        old_rest = applianceGetByIndex(RestURL.DEPLOYMENT, 'D')
        old_json = json.dumps(old_rest)
        new_json = old_json.replace(self.ip1, ip).replace(self.ip2, ip)
        new_rest = json.loads(new_json)
        appliancePostByIndex(RestURL.DEPLOYMENT, new_rest, 'D')
        
    def __configTunnelGroups(self):
        self.step.genStep('Add a new tunnel group')
        self.el_section = self.report.be.icon(attr=self.report.el['icon tunnel_section']).xpath
        self.tgname = genRandomChar(str_type="alphabet",length=8)
        self.report.be.link(ui_name=self.report.el['link def_add_name'], section=self.el_section).click(1)
        self.report.be.inputbox(ui_name=self.report.el['inputbox tunnel_name'], section=self.report.el['text sub_title']).set(self.tgname)
        self.report.be.button(ui_name=self.report.el['button add'], section=self.report.el['text sub_title']).click(1)
        self.report.waitWaitingDialogInvisiable()
        self.step.genStep('Configure the tunnel group and save')
        # 1.    Topology - MESH
        # 2.    Only Connect These Labels: All Labels
        # 3.    Cross Connect Interfaces: Off
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_mesh'], axes='preceding-sibling', section=self.el_section).set(True)
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_only_label'], axes='preceding-sibling', section=self.el_section).set(True)
        for wan_label in self.drive_data['wan_labels']:
            self.report.be.checkbox(ui_name=wan_label, section=self.report.el['text def_inter_con']).set(True)
        self.report.be.checkbox(ui_name=self.report.el['checkbox def_con_interface'], section=self.el_section).set(False)
        self.report.be.button(ui_name=self.report.el['button save'], section=self.el_section).click(1)
        self.report.waitWaitingDialogInvisiable()
        
    def __applyTunnelGroups(self):
        self.step.genStep('Apply the tunnel group to all appliances')
        self.report.be.link(ui_name=self.report.el['link def_manage_app']).click(1)
        self.page.be.checkbox(ui_name=self.tgname, section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel']).xpath).set(True)
        self.tree.select(self.tree.el['link tree_root'])
        self.page.be.button(ui_name=self.page.el['button apply'], section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel']).xpath).click(1)
        self.page.be.button(ui_name=self.page.el['button apply'], section=self.page.el['text sub_title']).click(1)
        self.page.waitWaitingDialogInvisiable()
        
    def __verifyTunnels(self, exp_ip):
        self.step.genStep('Verify tunnels on appliances')
        i = 0
        tunnel_rest = {}
        tunnel_num = {}
        while i < 20:
            self.step.genInfo('Sleep 30s to wait tunnel group applied')
            time.sleep(30)
            i += 1
            for hn in self.hostnames:
                tunnel_rest[hn] = applianceGetByIndex(RestURL.TUNNELS_CONFIG_AND_STATE, hn[-1])
                tunnel_num[hn] = len([x for x in list(tunnel_rest[hn].values()) if x['gms_marked'] and x['status'] == 'Up - Active'])
                self.step.genInfo('[%s] Tunnels number: %s' % (hn, tunnel_num[hn]))
            if tunnel_num == {'AOL-VXA':11,'AOL-ECVB':11,'AOL-ECVC':11,'AOL-VXD':9}:
                break
        assert_true(i < 20, 'Tunnels number is incorrect after 10 minutes')
        for hn in self.hostnames:
            other_hn = list(self.hostnames)
            other_hn.remove(hn)
            exp_tunnel = []
            act_tunnel = []
            for ohn in other_hn:
                if hn[-1] == 'D' or ohn[-1] == 'D':
                    exp_child = ['to_' + ohn + '_' + x + '-' + x for x in self.drive_data['wan_labels'][0:3]] # No ATT labels in appliance D
                else:
                    exp_child = ['to_' + ohn + '_' + x + '-' + x for x in self.drive_data['wan_labels']]
                exp_tunnel.extend(exp_child)
                tun_ch = [x for x in list(tunnel_rest[hn].values()) if x['alias'] == 'to_' + ohn + '_LTE-LTE'][0]
                if hn[-1] == 'D':
                    self.step.genInfo('[%s] %s src ip: expected: %s actual: %s' % (hn, tun_ch['alias'], exp_ip, tun_ch['source']))
                    assert_equal(exp_ip, tun_ch['source'])
                if ohn[-1] == 'D':
                    self.step.genInfo('[%s] %s dst ip: expected: %s actual: %s' % (hn, tun_ch['alias'], exp_ip, tun_ch['destination']))
                    assert_equal(exp_ip, tun_ch['destination'])
            for rest_item in list(tunnel_rest[hn].values()):
                if rest_item['gms_marked']:
                    act_tunnel.append(rest_item['alias'])
                    fast_fail = rest_item['threshold']['fastfail']
                    self.step.genInfo('[%s] %s fast fail: expected: 0 actual: %s' % (hn, rest_item['alias'], fast_fail))
                    assert_equal(0, fast_fail)
            self.step.genInfo('[%s] Tunnels: expected: %s actual: %s' % (hn, exp_tunnel, act_tunnel))
            assert_equal(sorted(exp_tunnel), sorted(act_tunnel))
        
    def test_TunnelGroupsAdvancedChangeWAN1IP(self):
        self.__changesWAN1IP(self.ip1)
        self.__configTunnelGroups()
        self.__applyTunnelGroups()
        self.__verifyTunnels(self.ip1)
        self.__changesWAN1IP(self.ip2)
        self.__verifyTunnels(self.ip2)
        
    def tearDown(self):
        try:
            self.gmsrest.removeApplyTunnelGroups()
            self.gmsrest.delTunnelGroups()
            time.sleep(60)
            self.__changesWAN1IP(self.ip1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
