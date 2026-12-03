import re
import time
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.test_vxoa_show_disk_verification_ecv
]

class test_vxoa_show_disk_verification_ecv(SystemVxoaVRFTemp, TestCase):
    """
    VXOA:  : Run "Show system disK" & verify if all disks show correct Size.
    author: Nithya Veluswamy
    Category/group: System
    Feature : CLI
    Supported version: <redacted-ip>+
    TE:
    Test Steps:
    1. Initializing Variables
    2. Run show system disk & get the actual disk Size
    3. Verify if Expected Disk Size & Actual Disk size are same.
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("######### Initializing variables ##########")
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.testbed_name = ApMgmGlobals.getTestbed().name

        self.step.genStep("######### Testbed Name : %s ############" % self.testbed_name)

        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps = GmsTestGlobals().getTestbed().SPs()
        self.spsessions = [ApplianceSession(x) for x in self.sps]


    def test_vxoa_show_disk_verification_ecv(self):
        sps_len = 2
        for i in range(0,sps_len):
            self.step.genStep(" ################# Run show system disk & get the actual disk Size #############")
            output = self.spsessions[i].execute(" show system disk")
            ds = 'disk_space'+str(i)

            self.exp_disk_space = self.drive_data[ds]
            self.act_disk_space = re.findall(r"Size:\s+(\d+) GB", output)

            self.step.genStep(" ########## Compare the Expected Disk Size & actual Disk size #############")
            x = 0
            for self.exp_size in self.exp_disk_space:
                assert_equal(self.exp_size,self.act_disk_space[x],"Disk ID %s Space is not as expected" % x)
                self.step.genStep(" Actual Disk size of Disk %s is %s as Expected " % (x,self.act_disk_space[x]))
                x = x+1

    def tearDown(self):
       pass



























# import re
# import time
# import pytest
# from api.common.apmgm_dependency import *
# from api.common.temp_dependency import *
# from api.common.vrcli import *
#
#
# pytestmark = [
#     pytest.mark.test_show_disk_verification
# ]
#
# class test_show_disk_verification(SystemVxoaVRFTemp, TestCase):
#     """
#     VXOA:  : Run "Show system disc" & verify if both disks show correct Size
#     author: Nithya Veluswamy
#     Category/group: ROUTING
#     Feature :
#     Supported version: <redacted-ip>+
#     TE: TE-1425
#     Test Steps:
#     1. Initializing Variables
#     2. Run show system disk & get the actual disk Size
#     3. Compare the Expected Disk Size & actual Disk size
#     """
#
#     def setUp(self):
#         self.step = StepGenerator(self.__class__.__doc__)
#         self.step.genStep("######### Initializing variables ##########")
#         self.drive_data = LoadDriveData.getDriveData(
#             os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
#         self.testbed_name = ApMgmGlobals.getTestbed().name
#
#         self.step.genStep("######### Testbed Name : %s ############" % self.testbed_name)
#
#         self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
#         self.sps = GmsTestGlobals().getTestbed().SPs()
#         self.spsessions = [ApplianceSession(x) for x in self.sps]
#         self.gmsrest = GmsRest()
#
#     def test_show_disk_verification(self):
#
#         sps_len = len(self.sps)
#
#         for i in range(0,sps_len):
#             hostname =self.sps[i]['name']
#             platform = re.search(r".*-(\w+)",hostname).groups(1)[0]
#             platform = platform[:-1]
#             self.step.genStep("############# Platform of Appliance %s : %s ###############" % (i,platform))
#             self.step.genStep(" ################# Run show system disk & get the actual disk Size #############")
#             output = self.spsessions[i].execute(" show system disk")
#             ds = 'disk_space'+str(i)
#             self.exp_disk_space = self.drive_data[ds]
#             self.act_disk_space = re.findall(r"Size:\s+(\d+) GB", output)
#
#             self.step.genStep(" ########## Compare the Expected Disk Size & actual Disk size #############")
#             assert_equal(self.exp_disk_space[0],self.act_disk_space[0],"Disk Space of First Disk is not as expected")
#             self.step.genStep(" Actual Disk size of First Disk is %s as Exoected " % self.act_disk_space[0])
#             assert_equal(self.exp_disk_space[1],self.act_disk_space[1],"Disk Space of Second Disk is not as expected")
#             self.step.genStep(" Actual Disk size of Second Disk is %s as Exoected " % self.act_disk_space[1])
#
#     def tearDown(self):
#        pass
#
#
#
#
#
#
#
#
#
