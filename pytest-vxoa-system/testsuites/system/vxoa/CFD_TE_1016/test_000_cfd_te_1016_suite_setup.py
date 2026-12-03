import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.test_CFD_TE_1016,
    pytest.mark.test_000_cfd_te_1016_suite_setup
]
class test_000_cfd_te_1016_suite_setup(TestCase):
    """
     VXOA- setup test case for CFD 1016.
    author: Natasha
    Test steps:
            1. Copying scapy scripts to tgs
            2. Change permission to execute the scripts
    Feature Name: AVC dataset
    Support From: 9.5.0+
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(
            sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.init()

    def init(self):
        self.file_names = ['send_icmp_flows.py.txt','send_icmp_flows1.py.txt','send_icmp_flows2.py.txt','send_icmp_flows3.py.txt','send_icmp_flows4.py.txt']
        self.tgs_info = createSpecificTgInfos(['tga', 'tgb'])
        #self.tga = self.tgs_info[0]  # Traffic Generator A
        self.tgb = self.tgs_info[1]  # Traffic Generator B

    def test_000_cfd_te_1016_suite_setup(self):
        for i in range(len(self.file_names)):
            self.copy_files(os.path.dirname(__file__) + '/' + self.file_names[i], self.tgb['login'], self.tgb['password'], self.tgb['mgmt_addr'],
                        self.file_names[i])
        self.scapy_file_permission()


    def copy_files(self, file, username, password, server_ip, dst_path):
        scp_cmd = 'sshpass -p %s scp -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no ' % password
        self.step.genInfo('Copying file %s to host %s !' % (file.split("/")[-1], server_ip))
        count = 0
        while count <= 2:
            res = os.system(scp_cmd + '%s  %s@%s:%s' % (file, username, server_ip, dst_path))
            # res = os.system(scp_cmd + os.path.dirname(os.path.abspath(__file__)) + '/%s  %s@%s:%s' % (
            # file, username, server_ip, dst_path))
            if not res:
                self.step.genInfo('Copying file %s to host %s done!' % (file.split("/")[-1], server_ip))
                return 1
            else:
                self.step.genWarning(
                    "ERROR: File %s could not be copied to host %s | Iteration %s " % (
                    file.split("/")[-1], server_ip, count))
                time.sleep(2)
                count += 1

    def scapy_file_permission(self):
        self.step.genInfo("chmod 777 %s" %self.file_names[0])
        for fname in self.file_names:
            cmd = f"chmod 777 /root/{fname}"
            self.step.genInfo(cmd)
            result = self.tgb['tgsess'].execute(cmd)
            self.step.genInfo(result)


    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.close(), self.tgb))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



