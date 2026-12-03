import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.backuprestore,
    pytest.mark.test_AppMaintBrRestoreValidation
]
class Test_AppMaintBrRestoreValidation(unittest.TestCase):
    """
    Sel-644:Validate all wrong backup file for restore.
    author: bdong
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_AppMaintBrRestoreValidation(self):
        self.step.genStep('Select the active backup entry.')
        self.br = br = BackupRestore()
        active_entry = [x for x in br.tb.data() if x[1] == 'true'][0]
        br.tb.select(active_entry[0])
        
        self.step.genStep('Verify button restore is disabled.')
        btn_restore = br.be.button(ui_name=br.el['button def_restore'])
        assert_false(btn_restore.is_enabled())
        
        self.step.genStep('Update an empty file as the backup file.')
        self.test_entry = test_entry = genRandomChar('alphabet', 12)
        os.mknod(test_entry)
        cur_path = os.getcwd()
        br.be.uploadfile(ui_name=br.el['button def_upload']).set(cur_path + ('/%s' % test_entry))
        br.waitWaitingDialogInvisiable()
        
        err_msg = br.el['text file_content_err_msg']
        self.step.genStep('Verify message "%s" is displayed.' % err_msg)
        assert_true(br.be.text(ui_name=err_msg).is_displayed())
        
        self.step.genStep('Download a backup file to selenium server.')
        inactive_entry = random.choice([x for x in br.tb.data() if x[1] == 'false'])[0]
        br.tb.select(inactive_entry)
        br.be.button(ui_name=br.el['button def_download']).click(20)
        
        self.step.genStep('Copy the backup file from selenium server to local computer and rename it.')
        char_list = list('!"#$%&\'()*+,./:;<=>?@[\\]^`{|}~')
        spec_chars = random.choice(char_list) + random.choice(char_list)
        self.neg_name = neg_name = random.choice([spec_chars, '.' + genRandomChar('alphabet', 1), genRandomChar('alphabet', 1) + '.'])
        sel_svr = GmsTestGlobals.getSelServer()
        doScp(sel_svr['login'], sel_svr['password'], sel_svr['mgmt_addr'], '~/Downloads/', inactive_entry, True)
        os.rename(inactive_entry, neg_name)
        
        self.step.genStep('Update a file which name is "%s"(invalid) as the backup file.' % neg_name)
        br.be.uploadfile(ui_name=br.el['button def_upload']).set(cur_path + ('/%s' % neg_name))
        
        self.step.genStep('Verify message "%s" is displayed.' % br.el['text file_name_err_msg1'])
        assert_true(br.be.text(ui_name=br.el['text file_name_err_msg1']).is_displayed())
        
        self.same_name = same_name = random.choice([x[0] for x in br.tb.data()])
        self.step.genStep('Update a file "%s" whose name has been already in the table.' % same_name)
        os.rename(neg_name, same_name)
        br.be.uploadfile(ui_name=br.el['button def_upload']).set(cur_path + ('/%s' % same_name))
        
        self.step.genStep('Verify message "%s" is displayed.' % br.el['text file_name_err_msg2'])
        assert_true(br.be.text(ui_name=br.el['text file_name_err_msg2']).is_displayed())
        
    def tearDown(self):
        try:
            files = os.listdir('.')
            test_entry = [x for x in [self.test_entry, self.neg_name, self.same_name] if x in files]
            if test_entry != []:
                os.remove(test_entry[0])
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
