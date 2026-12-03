import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import boto3
import os

pytestmark = [
    pytest.mark.systemtest_aws_dep_ecv,
    pytest.mark.test_23_large_scale
]
class test_23_large_scale(AwsdepecvTemp, TestCase):
    """
    VXOA-
    Azure ECV deployment of release 8.3 in region uswest1 with vm size c4.4xlarge .
    author: Natasha
    """
    def init(self):
        self.region_name = self.drive_data['region_name'][6]

        self.ec2 = boto3.resource('ec2', aws_access_key_id=self.drive_data['access_key'][0],
        aws_secret_access_key=self.drive_data['secret_key'][0],region_name=self.region_name)

        self.spssession1 = boto3.session.Session( aws_access_key_id=self.drive_data['access_key'][0],
        aws_secret_access_key=self.drive_data['secret_key'][0],region_name=self.region_name)

        self.ec2client1 = self.spssession1.client('ec2')
        self.IP_CIDR = self.drive_data['CIDR'][0]

        self.CidrBlock_mgmt0 = self.drive_data['CidrBlock'][0]
        self.CidrBlock_wan0 = self.drive_data['CidrBlock'][1]
        self.CidrBlock_lan0 = self.drive_data['CidrBlock'][2]

        self.ami_id = self.drive_data['imageid'][5]
        self.instancetype = 'c5.xlarge'

        self.keyname = 'ec2-key-pair'
        self.availabilityzone = 'ap-south-1a'

        self.tag = 'my_vpc_test23'#self.drive_data['vpc_tag'] #'my_vpc_test1'

        self.pem_key_location = "./testsuites//system//vxoa//aws_ecv_deployement_usecases//"
        self.ssh_key_file = os.path.join(self.pem_key_location, "%s.pem" % self.keyname)

        #self.download_vm_image()


    def test_23_large_scale(self):
        '''

        :return:
        '''

        self.create_key_pair()

        self.dep_aws_ecv()

        # instanceinfoDetails = {"ImageId":self.ami_id,
        #                        'InstanceType':self.instancetype,
        #                        'KeyName':self.keyname,
        #                        #'Placement':{'AvailabilityZone': self.availabilityzone},
        #                        'EnaSupport': True,
        #                        'SecurityGroups': [{'GroupName': 'mgmt0_sg', 'GroupId': self.sg_mgmt0.id}],
        #                         'SubnetId':self.subnet_mgmt0.id }
        #
        # self.verifyDeploymentInfo(ectag=self.tag,instanceinfoDetails_expected= instanceinfoDetails)

        sg_rule_parms = [
            {'IpProtocol': 'tcp',
             'FromPort': 443,
             'ToPort': 443,
             'IpRanges': [{'CidrIp': '0.0.0.0/0'}]},
            {'IpProtocol': 'tcp',
             'FromPort': 22,
             'ToPort': 22,
             'IpRanges': [{'CidrIp': '0.0.0.0/0'}]}
        ]
        self.modify_security_group(security_group_id=self.sg_mgmt0.id, sg_rules_list=sg_rule_parms)
        self.modify_security_group(security_group_id=self.sg_wan0.id, sg_rules_list=sg_rule_parms)

        sg_rule_parms = [
            {'IpProtocol': '-1',
             'FromPort': 0,
             'ToPort': 65535,
             'IpRanges': [{'CidrIp': '0.0.0.0/0'}]}
        ]
        self.modify_security_group(security_group_id=self.sg_lan0.id, sg_rules_list=sg_rule_parms)
        time.sleep(300)

        ip = self.get_instance_public_ip(ectag=self.tag)

        self.ssh_login(hostname=ip, username='admin', key_filename=self.ssh_key_file)


        self.changespPortal(hostname=ip,username="admin",key_filename=self.ssh_key_file)
        time.sleep(800)

        ip = self.get_instance_public_ip(ectag=self.tag)
        self.discoverAppliance(ip=ip)
        time.sleep(350)
        nepk = self.approveAppliance()
        time.sleep(300)

        self.step.genInfo("Validate SSH login")
        vm_ssh_client = self.ssh_login(hostname=ip, username='admin', password="<set-password>")
        if not vm_ssh_client:
            error_message = "Unable to establish ssh connection with Applinace IP: %s\n" % self.publicIP[0]
            assert_true(False, error_message)
        chan = vm_ssh_client.invoke_shell()
        chan.send("en\n")
        chan.send("conf t\n")
        buf = ""
        while "(config) #" not in buf:
            output = chan.recv(9999).decode("utf-8")
            buf = buf + output
            self.step.genInfo(buf)
        self.ssh_logout(vm_ssh_client)

        self.step.genInfo("Validate UI login to all appliances")
        self.HttpsLogintoEC2instance(publicIP=ip)


        assert_true(self.upgrade_vm_image(vmip=ip))
        self.after()
        self.del_aws_ecv()
        response = self.ec2client1.delete_key_pair(KeyName='ec2-key-pair')
        os.remove("./testsuites//system//vxoa//aws_ecv_deployement_usecases//ec2-key-pair.pem")

    def after(self):
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepks = map(lambda x: x['nePk'], self.appliances)
        self.step.genInfo("%s" %self.nepks)
        for nepk in self.nepks:
            self.removeAppliancesFromOrch(nepk)
        time.sleep(300)


