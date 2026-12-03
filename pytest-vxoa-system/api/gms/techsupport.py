import re
import zipfile
import lab_credentials
from .report import TabReport
from api.common.sel import Sel

class TechSupport(TabReport):
    """
    Load Tech Support tab from UI
    """
    def __init__(self):
        super(TechSupport, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link support'],self.be.el['gms_main_menu']['link tech_support']]
        self.el = self.be.el['gms_tech_support']
        
    def getCaseInfo(self):
        Sel().openURL("http://" + lab_credentials.get('autosupport_host') + "/cgi-bin/view_files.pl?customer=speak.local&num_recs=1&action=Apply")
        tb = self.getReportData("techsupport_table")
        filename = re.findall(r'Download\s(.*)', tb[0][4])[0]
        return {'timestamp':tb[0][0],'customer':tb[0][1],'casenum':tb[0][2],'desc':tb[0][3],'filename':filename,'filesize':tb[0][6]}

    def getFileInfo(self, filename):
        url = 'http://%s/cgi-bin/view_file_dir.pl?action=show&file_name=files/gms/speak.local/%s' % (lab_credentials.get('autosupport_host'), filename)
        Sel().openURL(url)
        return self.ui.getLocator("techsupport_fileinfo").text.split("\n")
    
    def waitProgressBar(self):
        self.be.wait(30).until(self.be.ec.visibility_of_element_located(("id", "pBar")))
        self.be.wait(600).until(self.be.ec.invisibility_of_element_located(("id", "pBar")))
    
    def genZipFile(self, zip_name, file_name, content):
        zf = zipfile.ZipFile(zip_name, mode='w', compression=zipfile.ZIP_DEFLATED)
        zf.writestr(file_name, content)
        zf.close()
        
