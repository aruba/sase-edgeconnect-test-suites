import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms_configuration_tunnelgroups_advanced,
    pytest.mark.test_tunnelgroups_advanced_remove_two_labels
]
class TestTunnelGroupsAdvancedRemoveTwoLabels(unittest.TestCase):
    """
    sel-1044:Remove labels from two WAN interfaces on two Appliances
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
        wan_label = self.gmsrest.getWANLabels(True)
        label1 = wan_label[self.drive_data['wan_labels'][1]]
        label2 = wan_label[self.drive_data['wan_labels'][2]]
        spsession_b = ApplianceSession(ApMgmGlobals.getApplianceByIndex('B'))
        self.cmds_b = [x for x in spsession_b.execute('show running-config').split('\r\n') if x.endswith(' label %s' % label1) or x.endswith(' label %s' % label2)]
        spsession_b.close()
        spsession_c = ApplianceSession(ApMgmGlobals.getApplianceByIndex('C'))
        self.cmds_c = [x for x in spsession_c.execute('show running-config').split('\r\n') if x.endswith(' label %s' % label1) or x.endswith(' label %s' % label2)]
        spsession_c.close()
        
    def __restoreLabels(self, hn, cmds):
        spsession = ApplianceSession(ApMgmGlobals.getApplianceByIndex(hn))
        for cmd in cmds:
            spsession.execute(cmd)
        spsession.close()
        
    def __deleteLabelsFromCLI(self, hn, cmds):
        self.step.genStep('Delete two labels from Appliance %s CLI' % hn)
        spsession = ApplianceSession(ApMgmGlobals.getApplianceByIndex(hn))
        for cmd in cmds:
            itms = cmd.split()
            itms.insert(0, 'no')
            itms.pop()
            spsession.execute(' '.join(itms))
        spsession.close()
        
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
        
    def __verifyTunnels(self, deleted=False):
        self.step.genStep('Verify tunnels on appliances')
        i = 0
        tunnel_rest = {}
        tunnel_num = {}
        exp_ul_num = {'AOL-VXA':7,'AOL-ECVB':5,'AOL-ECVC':5,'AOL-VXD':5} if deleted else {'AOL-VXA':11,'AOL-ECVB':11,'AOL-ECVC':11,'AOL-VXD':9}
        while i < 20:
            self.step.genInfo('Sleep 30s to wait tunnel group applied')
            time.sleep(30)
            i += 1
            for hn in self.hostnames:
                tunnel_rest[hn] = applianceGetByIndex(RestURL.TUNNELS_CONFIG_AND_STATE, hn[-1])
                tunnel_num[hn] = len([x for x in list(tunnel_rest[hn].values()) if x['gms_marked'] and x['status'] == 'Up - Active'])
                self.step.genInfo('[%s] Tunnels number: %s' % (hn, tunnel_num[hn]))
            if tunnel_num == exp_ul_num:
                break
        assert_true(i < 20, 'Tunnels number is incorrect after 10 minutes')
        for hn in self.hostnames:
            other_hn = list(self.hostnames)
            other_hn.remove(hn)
            exp_tunnel = []
            act_tunnel = []
            for ohn in other_hn:
                remain_lb = list(self.drive_data['wan_labels'])
                if deleted and (hn[-1] in ['B','C'] or ohn[-1] in ['B','C']):
                    remain_lb.remove(self.drive_data['wan_labels'][1])
                    remain_lb.remove(self.drive_data['wan_labels'][2])
                if hn[-1] == 'D' or ohn[-1] == 'D':
                    remain_lb.remove(self.drive_data['wan_labels'][3])
                exp_child = ['to_' + ohn + '_' + x + '-' + x for x in remain_lb]
                exp_tunnel.extend(exp_child)
            for rest_item in list(tunnel_rest[hn].values()):
                if rest_item['gms_marked']:
                    act_tunnel.append(rest_item['alias'])
                    fast_fail = rest_item['threshold']['fastfail']
                    self.step.genInfo('[%s] %s fast fail: expected: 0 actual: %s' % (hn, rest_item['alias'], fast_fail))
                    assert_equal(0, fast_fail)
            self.step.genInfo('[%s] Tunnels: expected: %s actual: %s' % (hn, exp_tunnel, act_tunnel))
            assert_equal(sorted(exp_tunnel), sorted(act_tunnel))
        
    def test_TunnelGroupsAdvancedRemoveTwoLabels(self):
        self.__configTunnelGroups()
        self.__applyTunnelGroups()
        self.__verifyTunnels(deleted=False)
        self.__deleteLabelsFromCLI('B', self.cmds_b)
        self.__deleteLabelsFromCLI('C', self.cmds_c)
        self.__verifyTunnels(deleted=True)
        
    def tearDown(self):
        try:
            self.gmsrest.removeApplyTunnelGroups()
            self.gmsrest.delTunnelGroups()
            time.sleep(60)
            self.__restoreLabels('B', self.cmds_b)
            self.__restoreLabels('C', self.cmds_c)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
