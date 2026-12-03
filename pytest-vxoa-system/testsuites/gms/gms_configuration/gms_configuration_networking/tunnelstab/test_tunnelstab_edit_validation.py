import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.test_tunnelstab_edit_validation
]
class TestTunnelsTabEditValidation(unittest.TestCase):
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
        
    def test_TunnelsTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.be.button(ui_name=self.report.vel['button def_underlay']).click(1)
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=20)
        self.report.vtb = self.report.tb(table=self.edit_section)
        
        self.step.genStep('Create a tunnel in this edit page.')
        self.tun_name1 = tun_name1 = genRandomChar("alphabet", 8)
        tun_ip = genIpAddr(qty=1)[0]
        mode = random.choice(['udp', 'gre', 'ipsec'])
        btn_add = self.report.be.button(ui_name=self.report.vel['button def_add_tunnel'],section=self.edit_section)
        btn_add.click(1)
        self.report.vtb.set(value={self.report.vel['table name']:tun_name1, self.report.vel['table remote_ip']:tun_ip, self.report.vel['table mode']:mode, self.report.vel['table auto_discover_mtu']:False, self.report.vel['table auto_max_bw']:False})
        
        self.step.genStep('Generate data for negative validation test.')
        tb_nm = self.report.vel['table name']
        td = [[self.report.vel['table remote_ip'], '192.168.1.256', self.report.vel['text err_msg_ip1']]]
        td.append([self.report.vel['table remote_ip'], random.choice(genRandomChar()), self.report.vel['text err_msg_ip1']])
        td.append([self.report.vel['table remote_ip'], '172.16.172', self.report.vel['text err_msg_ip1']])
        td.append([self.report.vel['table remote_ip'], (lab_credentials.get('ip_2727')), self.report.vel['text err_msg_ip2']])
        td.append([self.report.vel['table remote_ip'], (lab_credentials.get('ip_3140')), self.report.vel['text err_msg_ip3']])
        td.append([self.report.vel['table remote_ip'], tun_ip])
        td.append([tb_nm, random.choice('!"#$%&\'()*+,/:;<=>?@[\\]^`{|}~'), self.report.vel['text err_msg_name1']])
        td.append([tb_nm, '\ue007', self.report.vel['text err_msg_name2']])
        td.append([tb_nm, 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ012346789-_.'])
        td.append([self.report.vel['table mtu'], random.choice(genRandomChar()), self.report.vel['text err_msg_mtu1']])
        td.append([self.report.vel['table mtu'], '\ue007', self.report.vel['text err_msg_mtu2']])
        td.append([self.report.vel['table mtu'], random.choice([9001, 699]), self.report.vel['text err_msg_mtu3']])
        td.append([self.report.vel['table mtu'], random.choice([9000, 700])])
        max_bw = int(str(applianceGet(RestURL.SCALARS)['maxWanBandwidth']))
        td.append([self.report.vel['table max_bw'] % max_bw, random.choice(genRandomChar()), self.report.vel['text err_msg_maxbw1']])
        td.append([self.report.vel['table max_bw'] % max_bw, random.choice([max_bw, 1])])
        td.append([self.report.vel['table max_bw'] % max_bw, '\ue007', self.report.vel['text err_msg_maxbw2']])
        td.append([self.report.vel['table max_bw'] % max_bw, random.choice([max_bw + 1, 0]), self.report.vel['text err_msg_maxbw3']])
        td.append([self.report.vel['table max_bw'] % max_bw, random.choice([max_bw, 1])])
        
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
        
        

