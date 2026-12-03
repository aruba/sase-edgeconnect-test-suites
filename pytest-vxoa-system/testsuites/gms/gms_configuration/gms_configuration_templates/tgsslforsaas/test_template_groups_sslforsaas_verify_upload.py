import pytest
from api.common.gms_dependency import *
import gmsCliHelper

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslforsaas,
    pytest.mark.test_template_groups_sslforsaas_verify_upload
]
class TestTemplateGroupsSslforsaasvalidationupload(unittest.TestCase):
    """
    Verify the SSL for SaaS template-upload and replace button in New template group
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg =  TemplateGroups()
        self.els = dict(list(self.tg.be.el["gms_templates"].items()) + list(self.tg.be.el["gms_templates_sslforsaas"].items()))
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.path = self.drive_data['path'][0]
        self.certs = self.drive_data['cert_files'][0]
        self.cert_pfx = self.drive_data['cert_files'][1]
        temps = self.temps = self.els["link tn_sslforsaas"]
        self.page = SslforsaasTab()
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.panel = self.tg.be.icon(attr=self.els['icon temp_control_panel']).xpath
        self.save_btn = self.tg.be.button(ui_name=self.els['button save'], section=self.panel)
        
    def __selectapp(self):
        self.step.genStep("Select an appliance in the tree")
        self.spa = ApMgmGlobals.getAppliance()
        self.test_app = self.spa['mgmt_addr'] + ' ' + '(' + self.spa['name'].upper() + ')'
        self.tree = DynaTree()
        self.tree.select(self.test_app)
        
    def __compare(self,mi,name,lastname,time):
        self.expect_data = [mi,name,lastname,time]
        self.real_data = self.page.parseRest(applianceGet(self.page.rest))
        d = self.real_data[0][3][:-4]
        p = datetime.strptime(d, "%b %d %H:%M:%S %Y")
        ts = int((p - datetime(1970,1,1)).total_seconds())
        endtime = self.sessioncmd.execute("date -d @%d +'%s'" % (ts, '%a %b %d %H:%M:%S %Z %Y'))
        self.step.genInfo(endtime)
        self.data = self.real_data[0][:-1] + [endtime]
        self.step.genInfo("Certificates with expect: %s" % self.expect_data)
        self.step.genInfo("certificate with real: %s" % self.data)  
        assert_equal(self.expect_data,self.data)

    def test_TemplateGroupSslforsaasvalidationupload(self):
        self.step.genStep("create a new template group")
        self.groupname = genRandomChar('alphabet', 8)
        self.step.genStep("Create a new template group %s" % self.groupname)
        self.tg.addTempGroup(self.groupname)
        self.step.genStep("Switch to template %s." % self.els["link tn_sslforsaas"])
        self.tg.switchTemplate(self.els["link tn_sslforsaas"])
        
        self.sessioncmd = gmsCliHelper.createGmsCliSession()

        self.step.genStep("choose custom ca certificate and choose decrypt-use ca certificate")
        self.tg.be.radiobutton(ui_name=self.els["radiobutton decrypt_ca"], ignore_hidden=True, axes='preceding-sibling').set()
        self.tg.be.button(ui_name=self.els["button approve"], ignore_hidden=True,section=self.els['section ssl_decypt']).click(3)
        
        self.tg.be.radiobutton(ui_name=self.els["radiobutton custom_ca"], ignore_hidden=True, axes='preceding-sibling').set(True)
        
        self.step.genStep("upload a pfx and a right password")
        self.tg.be.button(ui_name = self.els["button add_cert"], ignore_hidden = True).click(1)
        self.tg.be.checkbox(ui_name = self.els["checkbox pfx"],section=self.els['section add_cert']).click(1)
        self.tg.be.uploadfile(ui_name = self.els['uploadfile cert'], section=self.els['section add_cert']).set(self.path + self.cert_pfx + '.pfx')
        self.tg.be.inputbox(ui_name= self.els['inputbox password'], section=self.els['section add_cert']).set(self.drive_data['password'][0])
        self.tg.be.button(ui_name = self.els['button dialog_add'], section=self.els['section add_cert']).click(2)
        self.tg.waitWaitingDialogInvisiable()
        
        self.step.genStep("click save and apply template, at last compare with the restapi")
        self.__selectapp()
        self.tg.applyTemp(self.temps,timeout=10)
        
        self.step.genInfo('show the restapi and my expect data')
        mi='Yes'
        time1=self.tg.be.icon(attr=self.els['icon expirationlabel'],num='2').text
        self.__compare(mi,self.cert_pfx,self.cert_pfx,time1)
    
        self.step.genStep("click delete and check the status")
        self.tg.be.button(ui_name = self.els["button delete_cert"], ignore_hidden = True).click(1)
        self.tg.applyTemp(self.temps,timeout=10)
        
        self.step.genInfo('show the restapi and my expect data')
        name1 = 'Ecorg'
        lastname1 = ''
        time2= ''
        self.expect_data1 = [[mi,name1,lastname1,time2]]
        self.real_data1 = self.page.parseRest(applianceGet(self.page.rest))
        assert_equal(self.expect_data1,self.real_data1)
        
        self.step.genStep("repeat step2 and upload a pem and key ")
        self.tg.be.radiobutton(ui_name=self.els["radiobutton custom_ca"], ignore_hidden=True, axes='preceding-sibling').set(True)
        
        self.step.genStep('upload a PEM and key in template group')
        self.tg.be.button(ui_name=self.els["button add_cert"], ignore_hidden=True).click(1)
        self.tg.be.uploadfile(ui_name=self.els['uploadfile cert'], section=self.els['section add_cert']).set(self.path + self.certs + '.pem')
        self.tg.be.uploadfile(ui_name=self.els['uploadfile key'], section=self.els['section add_cert']).set(self.path + self.certs + '.key')
        if 'none' not in self.certs:
            self.tg.be.inputbox(ui_name=self.els['inputbox passphrase'], section=self.els['section add_cert']).set(self.drive_data['passphrase'][0])
        self.tg.be.button(ui_name=self.els['button dialog_add'], section=self.els['section add_cert']).click(1)
        self.tg.waitWaitingDialogInvisiable()
        self.tg.applyTemp(self.temps,timeout=10)
        
        self.step.genInfo('show the restapi and my expect data')
        time3 = self.tg.be.icon(attr=self.els['icon expirationlabel'],num=2).text
        self.__compare(mi,self.certs,self.certs,time3)
        
        self.step.genStep("choose back to ----Do Not Decrypt SSL Traffic")
        self.tg.be.radiobutton(ui_name=self.els["radiobutton no_decrypt"], ignore_hidden=True, axes='preceding-sibling').set(True)
        self.tg.applyTemp(self.temps,timeout=10)
        
        self.step.genInfo('show the restapi and my expect data')
        mi1='No'
        name2 = ''
        lastname2 = ''
        self.end_data = [[mi1,name2,lastname2,time2]]
        self.real_end = self.page.parseRest(applianceGet(self.page.rest))
        assert_equal(self.end_data,self.real_end)
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            self.tg.switchTempGroup(self.els["default_temp_group"])
            self.tg.selectTemplates(self.temps)
            self.tg.applyTemp(self.temps,timeout=10)
            gmsCliHelper.closeGmsCliSession(self.sessioncmd)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
