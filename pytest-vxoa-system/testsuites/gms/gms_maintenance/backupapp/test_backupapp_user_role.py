import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.backupapp,
    pytest.mark.test_backupapp_user_role,
    pytest.mark.userrole
]
class TestBackupappUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Backup Now
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.bn = BackupApp()
        self.init_el = self.bn.be.el['initialization']
        self.common_el = self.bn.be.el['common_element']
        self.tree = DynaTree()
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        time.sleep(3)
        self.tree.select(self.bn.be.el['gms_tree']['link tree_root'])
        time.sleep(1)
        self.menu.open(self.menu.el['link administration'],self.menu.el['link mtn_mgmt_backup'])
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can backup appliance configration." % self.bn.be.el['gms_user_management']['text role_net_mgmt'])
            self.bn.be.button(ui_name=self.bn.elb['button start']).click(1)
            self.bn.be.wait(30).until(self.bn.be.ec.element_to_be_clickable(self.bn.be.button(ui_name=self.bn.elb['button close']).xpath))
            bk_rst = self.bn.tb.data(self.bn.elb['table status'], True) 
            assert_true(self.bn.elb['text dynamic_status_after'] == bk_rst[0][0] == bk_rst[1][0])
            self.bn.be.button(ui_name=self.bn.elb['button close']).click(1)
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.bn.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.bn.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.bn.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)
            Logout().logout()
            
    def test_backupappUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.bn.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.bn.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Sel().createScreenShotOnFailure(time.ctime() + self.id())
            Sel().refresh()
            cfg_his = ConfHistory()
            self.menu.open(cfg_his.menu_nav[0], cfg_his.menu_nav[1])
            cfg_his.delCfg()
            cfg_his.be.icon(attr=cfg_his.be.el['common_element']['icon dlg_titlebar_close'], section=cfg_his.el['text title']).click(0.5)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
