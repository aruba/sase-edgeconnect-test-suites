import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslcacerts,
    pytest.mark.test_template_groups_sslcacerts_validation_apply_temp
]
class TestTemplateGroupsSslcacertsValidationapplytemp(unittest.TestCase):
    """
    Verify the apply template dialog can show the right information
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login()) 
        
    def __selectapp(self):
        self.step.genStep("Select an appliance in the tree")
        self.spa = ApMgmGlobals.getAppliance()
        self.test_app = self.spa['mgmt_addr'] + ' ' + '(' + self.spa['name'].upper() + ')'
        self.tree = DynaTree()
        self.tree.select(self.test_app)
        
    def __applytemp(self):
        self.tb = tb = self.tg.tb(table=self.els['section apply_templates'])
        self.tg.be.button(ui_name=self.els['button save'],section=self.tg.be.icon(attr=self.els['icon temp_control_panel'],comment='Template control panel').xpath).click(1)
        self.tg.waitWaitingDialogInvisiable()
        self.tg.be.button(ui_name=self.els['button apply_templates']).click(5)
        self.tg.be.button(ui_name=self.els['button apply'], ignore_hidden=True).click(3)
        self.tg.waitProgressBarInvisiable(10)
        self.text = self.tg.be.icon(attr=self.els['icon tempname'],section=self.els['section apply_templates']).text
        self.tbdata = self.tb.data(columns = self.els['table last_apply'],included = False)
        self.tg.be.button(ui_name=self.els['button close'], ignore_hidden=True,section=self.els['section apply_templates']).click(1)
        
    def __namecompare(self,tempname):
        assert_true(tempname in self.text)
        
    def __compare(self,ip,name,lastname,username,result):
        self.expect_data = [ip,name,lastname,username,result,'Successful','Request performed successfully']
        self.real_data = self.tbdata
        self.step.genInfo("Certificates with expect: %s" % self.expect_data)
        self.step.genInfo("certificate with real: %s" % self.real_data)  
        assert_true(self.expect_data in self.real_data)
        
    def test_TemplateGroupSslcacertsvalidationapplytemp(self):
        self.tg = TemplateGroups()
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tgname = genRandomChar('alphabet', 8)
        self.tgme = genRandomChar('alphabet', 10)
        self.path = self.drive_data['path'][0]
        tg = self.tg
        self.els = dict(list(tg.be.el["gms_templates"].items()) + list(tg.be.el["gms_templates_sslcacerts"].items()))
        els = self.els
        temps = self.tg.be.el["gms_templates"]["link tn_sslcacerts"]
        
        self.step.genStep("create a new template group name")
        self.__selectapp()
        self.tg.addTempGroup(self.tgname)
        self.tg.switchTemplate(els["link tn_sslcacerts"])
        self.tg.selectTemplates(temps)
        self.tg.applyTemp(temps)

        self.step.genStep("click apply template again and check the result")
        self.__applytemp()
        
        ip1 = self.spa['name'].upper()
        miname = 'sslCACerts'
        username2 = 'admin'
        result2 = 'None'
        name1 = self.tgname
        self.__namecompare(self.tgname)
        self.__compare(ip1,miname,name1,username2,result2)
        
        self.step.genStep("click change the merge into replace, save and click apply template again")
        tg.be.radiobutton(ui_name=els["radiobutton replace"], ignore_hidden=True, axes='preceding-sibling').set(True)  
        self.tg.be.button(ui_name=self.els["button save"]).click(5)
        self.__applytemp()
        di_data = "Template config has changed"
        self.__compare(ip1,miname,self.tgname,username2,di_data)
        
        self.step.genStep("save as the other template group, click apply template and then click apply")
        self.tg.be.button(ui_name=self.els["button saveas"]).click(5)
        self.tg.be.inputbox(ui_name=self.els['inputbox tg_name']).set(self.tgme)
        self.tg.be.button(ui_name = self.els['button save'], section = self.els['section createtg']).click(3)

        self.__applytemp()

        result_new = 'Template group name differs and Template config has changed'
        self.__compare(ip1,miname,name1,username2,result_new)
        
        self.step.genStep(" click apply template,click apply again")
        self.__applytemp()

        self.__namecompare(self.tgme)
        self.__compare(ip1,miname,self.tgme,username2,result2)
        
        Logout().logout()

        self.step.genStep("login into as the mgmtuser ")
        self.init_el = self.tg.be.el['initialization']
        user = self.init_el['text mgmt_user']
        assert_true(Login().login(user,user))
        
        self.step.genStep("Enter into the first added template group and choose temps, click apply template,click apply")
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tg.switchTempGroup(self.tgname)
        self.tg.selectTemplates(temps)
        self.__selectapp()
        self.__applytemp()

        diff_name = 'Template group name differs'
        self.__compare(ip1,miname,self.tgme,username2,diff_name)
        
        self.step.genStep("click apply template,click apply again")
        self.__applytemp()

        nowuser = 'mgmtuser'
        self.__compare(ip1,miname,name1,nowuser,result2)
        
    def tearDown(self):
        try:
            self.step.genStep("Delete the new template group")
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
