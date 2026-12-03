import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslcacerts,
    pytest.mark.test_template_groups_sslcacerts_validation_search
]
class TestTemplateGroupsSslcacertsValidationsearch(unittest.TestCase):
    """
    Verify inputbox search can search right information
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login()) 
        
    def __config(self):
        for name in self.drive_data['cert_files']:
            self.step.genStep('Add PEM certificate file %s' % name)
            self.tg.be.button(ui_name = self.els["button addcert"], ignore_hidden = True).click(1)
            self.tg.be.uploadfile(ui_name = self.els['uploadfile cert'], section=self.els['section add_cert']).set(self.path + name + '.pem')
            self.tg.be.button(ui_name = self.els['button dialog_add'], section=self.els['section add_cert']).click(1)
            self.tg.waitWaitingDialogInvisiable()
       
    def test_TemplateGroupSslcacertsvalidationsearch(self):
        self.tg = TemplateGroups()
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tgname = genRandomChar('alphabet', 8)
        self.path = self.drive_data['path'][0]
        tg = self.tg
        self.els = els = dict(list(tg.be.el["gms_templates"].items()) + list(tg.be.el["gms_templates_sslcacerts"].items()))

        self.step.genStep("Create a new template group and switch to template %s" % els["link tn_sslcacerts"])
        tg.addTempGroup(self.tgname)
        tg.switchTemplate(els["link tn_sslcacerts"])
        
        self.step.genStep("add a lot of PEM certificates to prepare for search")
        self.__config()
        self.tg.be.button(ui_name = self.els['button save']).click(1)
        self.tg.waitWaitingDialogInvisiable()
        
        self.step.genStep("check the search can work well")
        self.search_columns = [self.els['table hdr_issuedto']]
        self.tables = [self.tg.tb]
        
        for n,tb in enumerate(self.tables):
            orig_table = self.tg.tb.data()
            columns = list(map(list, list(zip(*orig_table))))[tb.header.index(self.search_columns[n])]
            search_keys = [random.choice([x for x in columns if x])]
            search_keys.extend([genRandomChar('alphabet', 10),'\ue007'])
            for key in search_keys:
                self.step.genStep('Input key "%s".' % key)
                self.tg.be.inputbox(ui_name=self.els['inputbox search'], section=self.tg.tb.table, ignore_hidden=True).set(key)
                self.step.genStep('Verify entries can be filterd correctly.')
                exp_table = orig_table if key == '\ue007' else [x for x in orig_table if any(isinstance(y, str) and key in y for y in x)]
                cur_table = self.tg.tb.data()
                self.step.genInfo('Cur data: %s, exp data: %s.' % (cur_table, exp_table))
                assert_true(assertRecordsEqual(cur_table, exp_table))
                
    def tearDown(self):
        try:
            self.step.genStep("Delete the new template group")
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
