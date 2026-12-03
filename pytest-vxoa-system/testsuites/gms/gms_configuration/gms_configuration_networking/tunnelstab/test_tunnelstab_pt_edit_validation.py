import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.test_tunnelstab_pt_edit_validation
]
class TestTunnelsTabPtEditValidation(unittest.TestCase):
    """
    Function validation after click edit
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        this_app = ApMgmGlobals.getAppliance()
        self.appliance_1 = this_app['mgmt_addr'] + ' ' + '(' + this_app['name'].upper() + ')'
        self.tree.select(self.appliance_1)
        self.menu = Menu()
        self.report = TunnelsTab()
        self.common_el = self.report.be.el['common_element']
        self.report.vel=self.report.be.el['vxoa_conf_app_tunnel']
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_TunnelsTabPtEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.be.button(ui_name=self.report.vel['button def_pt']).click(1)
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=20)
        self.report.vtb = self.report.tb(table=self.edit_section)
        
        self.step.genStep('Create a tunnel in this gms.')
        tun_name = genRandomChar("alphabet", 8)
        tun_ip = genIpAddr(qty=1)[0]
        btn_add = self.report.be.button(ui_name=self.report.vel['button def_add_tunnel'],section=self.edit_section)
        self.report.vtb.delete()
        btn_add.click(1)
        self.report.vtb.set(row=1,value={self.report.vel['table pt_pt_tunnel']:tun_name, self.report.vel['table pt_remote_ip']:tun_ip,self.report.vel['table pt_auto_max_bw']:False})

        self.step.genStep('Generate data for negative validation test.')
        tb_nm = self.report.vel['table pt_pt_tunnel']
        td = [[self.report.vel['table pt_remote_ip'], '192.168.1.256', self.report.vel['text err_msg_ip1']]]
        td.append([self.report.vel['table pt_remote_ip'], random.choice(genRandomChar()), self.report.vel['text err_msg_ip1']])
        td.append([self.report.vel['table pt_remote_ip'], '172.16.172', self.report.vel['text err_msg_ip1']])
        td.append([self.report.vel['table pt_remote_ip'], (lab_credentials.get('ip_2727')), self.report.vel['text err_msg_ip2']])
        td.append([self.report.vel['table pt_remote_ip'], (lab_credentials.get('ip_3140')), self.report.vel['text err_msg_ip3']])
        td.append([self.report.vel['table pt_remote_ip'], tun_ip])
        td.append([tb_nm, random.choice('!"#$%&\'()*+,/:;<=>?@[\\]^`{|}~'), self.report.vel['text err_msg_name1']])
        td.append([tb_nm, '\ue007', self.report.vel['text err_msg_name2']])
        td.append([tb_nm, 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ012346789-_.'])
        max_bw = int(str(applianceGet(RestURL.SCALARS)['maxWanBandwidth']))
        td.append([self.report.vel['table pt_max_bw'] % max_bw, random.choice(genRandomChar()), self.report.vel['text err_msg_maxbw1']])
        td.append([self.report.vel['table pt_max_bw'] % max_bw, random.choice([max_bw, 1])])
        td.append([self.report.vel['table pt_max_bw'] % max_bw, '\ue007', self.report.vel['text err_msg_maxbw2']])
        td.append([self.report.vel['table pt_max_bw'] % max_bw, random.choice([max_bw + 1, 0]), self.report.vel['text err_msg_maxbw3']])
        td.append([self.report.vel['table pt_max_bw'] % max_bw, random.choice([max_bw, 1])])
        
        for i in td:
            if len(i) == 3:
                self.step.genStep('Input value "%s" to field "%s".' % (i[1], i[0]))
                self.report.vtb.set(value={i[0]:i[1]})
                self.step.genStep('Verify error message "%s" is given.' % i[2])
                assert_true(self.report.be.text(ui_name=i[2]).is_displayed())
            else:
                self.step.genStep('Input normal value "%s" to field "%s".' % (i[1], i[0]))
                self.report.vtb.set(value={i[0]:i[1]})
                self.step.genStep('Verify all the alert message is concealed.')
                assert_false(self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg']).is_displayed())
                
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
