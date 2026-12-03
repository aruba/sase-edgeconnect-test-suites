import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import *
from distutils.version import StrictVersion
from api.common.utils import doScp
from testsuites.system.common.VmWareTools import VmWareTools
import urllib.request, urllib.error, urllib.parse, glob
from os import rename
import tarfile

import pdb

logger = logging.getLogger(__name__)
pytestmark = [
    pytest.mark.systemtestsNo,
    pytest.mark.test_vm_cloner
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
        self.vm1_name = 'mfg-{0}'.format(self.img_ver)
        #self.vm1_name = 'sd-wan1'
        #self.vm2_name = self.drive_data["vSphereVm2"][1]  # ekundel_tgc
        #self.vm2_ip = self.drive_data["vSphereVm2"][0]    # VM IP
        self.img_iso = 'mfgcd-{0}.iso'.format(self.img_ver)
        self.img_url = self.drive_data["image_url"][0]
        self.img_model = self.drive_data["image_model"][0]
        self.img_ova = '{0}-{1}.ova'.format(self.img_model,self.img_ver)        
        self.img_ovf = '{0}-{1}.ovf'.format(self.img_model,self.img_ver)        
        self.img_vmdk = '{0}-{1}.vmdk'.format(self.img_model,self.img_ver)        
        self.img_ovf = 'mfgcd-{0}.iso'.format(self.img_ver)
        self.img_location = self.drive_data["img_location"][1]
        #self.tmp_ovf = '{0}/{1}/{2}/{3}'.format(self.img_url,self.img_location,self.img_ver,'mfg.ovf')
        #self.tmp_iso = '{0}/{1}/{2}/{3}'.format(self.img_url,self.img_location,self.img_ver, self.img_iso)
        self.tmp_ova = '{0}/{1}/{2}/ova/{3}'.format(self.img_url,self.img_location,self.img_ver, self.img_ova)
        self.xfer_station = self.drive_data["localFolder"][0]
        self.step.genStep("VM deployment from OVA")
        time.sleep(0.5)


    def test_CloneVmFromOva(self):
        self.step.genStep("Start Upgrade and Image Testing")
        logger.info('{0}, {1}, {2} {3}'.format(self.vs_host, self.vs_user, self.vs_pwd, self.vs_port))

        # get ova and extract ovf, vmdk
        ovaName = '{0}/{1}'.format(self.xfer_station,self.img_ova)
        ovfName = '{0}/{1}/{2}'.format(self.xfer_station, self.img_ver, self.img_ovf)
        vmdkName = '{0}/{1}/{2}'.format(self.xfer_station, self.img_ver, self.img_vmdk)
        vmFolder = '/vmfs/volumes/datastore1/{0}'.format(self.img_ver)
        if 0:
            # get ova from img-server to run_test folder
            if not len(glob.glob(ovaName)):
                urllib.request.urlretrieve(self.tmp_ova, ovaName) 
        if 0:
            # un-tar the file to a
            tar = tarfile.open(ovaName, "r:*")
            if tarfile.is_tarfile(ovaName):
                path = "{0}/{1}/".format(self.xfer_station, self.img_ver)
                os.mkdir(path)
                tar.extractall(path)
            # copy vmdk to vSphere datastore1 folder
            #doScp(self.vs_user, self.vs_pwd, self.vs_host, '/vmfs/volumes/datastore2', [vmdkName])

        # Login to vSphere
        vmInst = VmWareTools(self.vs_host, self.vs_user, self.vs_pwd, self.vs_port)
        vmInst.vSphereLogin()
        
        # deploy the ovf template
        if 1:
            #pdb.set_trace()
            #vmInst.deployVmOvfAndVmdk(self.vm1_name, ovfName, vmdkName)
            vmInst.clone_vm(self.vm1_name, 'vm1', 'vm1') # datacenter_name
            
            # remove from inventory
            #vmInst.changeVersion(self.vm1_name)
            # add back to inventory
            
            
            #vmInst.editVmHardDrive(self.vm1_name, self.img_vmdk)
        # change the NIC
        network_name = 'gi1-vr1'
        #vmInst.changeVmNic(self.vm1_name, network_name)
        # power on the vm
        #vmInst.vSpherePower(self.vm2_name, 1)
        vmInst.disconnectHost()
      
    def tearDown(self):
        try:
            self.step.genStep("Test Done")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            logger.info('Test Complete')
