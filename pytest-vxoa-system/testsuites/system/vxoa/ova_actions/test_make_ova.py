import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import *
from distutils.version import StrictVersion
from api.common.utils import doScp
from testsuites.system.common.VmWareTools import VmWareTools
import urllib.request, urllib.error, urllib.parse, glob

import pdb

logger = logging.getLogger(__name__)
pytestmark = [
    pytest.mark.systemtestsNo,
    pytest.mark.test_ova_creator
]
class TestSWUpgradeNoWriteMemValidation(TestCase):
    """
    Verify the appliance can be upgraded without saving the configuration prior to reboot
    author: ekundel
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.vs_host = self.drive_data["vSphereHost"][0] # <redacted-ip>
        self.vs_port = self.drive_data["vSpherePort"][0] # 22
        self.vs_user = self.drive_data["vSphereUser"][0]  # root
        self.vs_pwd = self.drive_data["vSpherePw"][0]
        self.img_ver = self.drive_data["image_versions"][0]
        self.cpx_name = 'mfg-cpx-{0}'.format(self.img_ver)
        self.vm1_name = 'mfg-{0}'.format(self.img_ver)
        #self.vm1_name = 'ecorg'
        self.vm2_name = self.drive_data["vSphereVm2"][1]  # ekundel_tgc
        self.vm2_ip = self.drive_data["vSphereVm2"][0]    # VM IP
        self.img_iso = 'mfgcd-{0}.iso'.format(self.img_ver)
        self.img_url = self.drive_data["image_url"][0]
        self.img_location = self.drive_data["img_location"][0]
        self.xfer_station = self.drive_data["localFolder"][0]
        self.tmp_ovf = '{0}/{1}/{2}/{3}'.format(self.img_url,self.img_location,self.img_ver,'mfg.ovf')
        self.tmp_iso = '{0}/{1}/{2}/{3}'.format(self.img_url,self.img_location,self.img_ver, self.img_iso)
        self.step.genStep("OVA Builder Testing")
        time.sleep(0.5)


    def test_OvaCreater(self):
        self.step.genStep("Start Upgrade and Image Testing")
        logger.info('{0}, {1}, {2} {3}'.format(self.vs_host, self.vs_user, self.vs_pwd, self.vs_port))

        # copy iso to vSphere       
        isoName = '{0}/{1}'.format(self.xfer_station,self.img_iso)
        ovfName = '{0}/mfg.ovf'.format(self.xfer_station)
        if 1:
            # get iso from img-server to run_test folder
            if not len(glob.glob(isoName)):
                urllib.request.urlretrieve(self.tmp_iso, isoName) # self.img_iso
            # copy iso to vSphere datastore1 folder
            doScp(self.vs_user, self.vs_pwd, self.vs_host, '/vmfs/volumes/datastore1', [isoName]) #[isoName] [self.tmp_iso]
            # get mfg.ovf from img-server to run_test folder
            if not len(glob.glob(ovfName)):
                urllib.request.urlretrieve(self.tmp_ovf, ovfName) #"mfg.ovf"
  
        # Login to vSphere
        vmInst = VmWareTools(self.vs_host, self.vs_user, self.vs_pwd, self.vs_port)
        vmInst.vSphereLogin()
        
        #pdb.set_trace()
        # deploy the ovf template
        if 1:
            #vmInst.deployVmOvfTemplate1(ovfName)
            vmInst.deployVmOvfTemplate(ovfName, self.vm1_name)
            #vmInst.renameVm('ecorg', self.vm1_name)
            # remove from inventory
            #vmInst.changeVersion(self.vm1_name)
            # add back to inventory

        # Add a CD drive to the VM using the ISO
        if 0:
            vmInst.addCdDvdToVm(self.vm1_name, self.img_iso)

        # Export the vmdk file and run the mkova script on it
        if 0:
            vmInst.exportVmOvfVmdk(self.vm1_name) # 'ecorg.vmdk'
        
        # Add a 2nd hard drive to a VM and attach the vmdk file to it
        if 0:
            vmdk_file = 'ecorg'
            vmInst.addHardDriveToVm(self.vm2_name, vmdk_file)

        # power off the VM
        if 0:
            vmInst.vSpherePower(self.vm2_name, 0)
        # Modify the debug_default_db.cpx file
        
        # Export the cpx vmdk file and run the mkova script on it
        if 0:
            vmInst.exportVmOvfVmdk(self.vm1_name) # 'ecorg.vmdk'

        # remove the 2nd hard drive
        #vmInst.vSpherePower(self.vm2_name, 0)
        # power on the vm
        #vmInst.vSpherePower(self.vm2_name, 1)
        vmInst.disconnectHost()
      
    def tearDown(self):
        try:
            self.step.genStep("Test Done")
            #self.sp_sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            logger.info('Test Complete')
