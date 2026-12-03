import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
import json
import os
import New_appliancehelper
import boto3
from botocore.exceptions import ClientError
import logging
import paramiko
import botocore

# logger config
logger = logging.getLogger()
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s: %(levelname)s: %(message)s')

class AwsdepecvTemp(FlowsHelpers):
    """
    Template file for aws ecv deployment
    author: Natasha Tiwari

    Pre-requisite: Generate ssh-keys pair in drive data
    """


    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.init()


    def create_vpc(self,IP_CIDR=(lab_credentials.get('ip_3034') + '/24'),tag='test1'):
        """
        Creates a  VPC in the configured availability zone.
        """
        try:

            vpc = self.ec2.create_vpc(CidrBlock=IP_CIDR)
            vpc.wait_until_available()

            # Assign a name to the VPC
            vpc.create_tags(Tags=[{"Key": "Name", "Value": tag}])
            vpc.wait_until_available()
            self.step.genStep(vpc.id)
        except ClientError:
            logger.exception('Could not create default vpc.')
            raise
        else:
            return vpc

    def create_and_attach_ig(self,vpc):
        """
        Creates and attach internet gateway for VPC in the configured availability zone.
        """
        try:
            # Create and Attach the Internet Gateway
            ig = self.ec2.create_internet_gateway()
            vpc.attach_internet_gateway(InternetGatewayId=ig.id)
        except ClientError:
            logger.exception('Could not create default vpc.')
            raise
        else:
            return ig

    def create_rtb(self,vpc,ig):
        """
        Creates route table and attach internet gateway for VPC in the configured availability zone.
        """
        try:
            # Create a route table and a public route to Internet Gateway
            route_table = vpc.create_route_table()
            route = route_table.create_route(
                DestinationCidrBlock=('0.0.0.0/0'),
                GatewayId=ig.id
            )
            self.step.genStep(route_table.id)
        except ClientError:
            logger.exception('Could not create default vpc.')
            raise
        else:
            return route_table

    def create_subnet(self,CidrBlock, VpcId,AvailabilityZone):
        """
        Creates route table and attach internet gateway for VPC in the configured availability zone.
        """
        try:
            # Create a Subnet
            subnet = self.ec2.create_subnet(CidrBlock=CidrBlock, VpcId=VpcId,AvailabilityZone=AvailabilityZone)
            self.step.genStep(subnet.id)
        except ClientError:
            logger.exception('Could not create default vpc.')
            raise
        else:
            return subnet

    def create_instances(self,imageid,instancetype,keyname,mincount,maxcount,sg,subnet_id):

        instances = self.ec2.create_instances(
            ImageId=imageid,
            MinCount=mincount,
            MaxCount=maxcount,
            InstanceType=instancetype,
            KeyName=keyname,
            NetworkInterfaces = [{
                'SubnetId': subnet_id,
                'DeviceIndex': 0,
                'AssociatePublicIpAddress': True,
                'Groups': sg
            }],
            TagSpecifications=[
                {
                    'ResourceType': 'instance',
                    'Tags': [
                        {
                            'Key': 'Name',
                            'Value': 'my-ec2-instance'
                        }
                    ]
                }
            ]
        #Placement={'AvailabilityZone':self.availabilityzone}
        )
        instances[0].wait_until_running()
        return instances

    def create_security_group(self,groupname,description,vpcid):
        sg = self.ec2.create_security_group(GroupName=groupname, Description=description, VpcId=vpcid)
        return sg

    def modify_security_group(self,security_group_id,sg_rules_list):
        try:
           #     for rule in group.rules:
            response = self.ec2client1.authorize_security_group_ingress(GroupId=security_group_id, IpPermissions=sg_rules_list)
        except ClientError as e:
            logger.exception('Could not modify sg')
            raise

    def terminate_instances(self,instance_id):
        waiter = self.ec2client1.get_waiter('instance_terminated')
        self.ec2client1.terminate_instances(InstanceIds=instance_id)
        waiter.wait(InstanceIds=instance_id)

    def del_eni(self, ec2, vpcid):
        vpc_resource = ec2.Vpc(vpcid)
        enis = vpc_resource.network_interfaces.all()
        if enis:
            for eni in enis:
                try:
                    eni.delete(DryRun=False)
                except boto3.exceptions.Boto3Error as e:
                    print(e)


    def del_igw(self,ec2, vpcid):
        """ Detach and delete the internet-gateway """
        vpc_resource = ec2.Vpc(vpcid)
        igws = vpc_resource.internet_gateways.all()
        if igws:
            for igw in igws:
                try:
                    igw.detach_from_vpc(
                        VpcId=vpcid
                    )
                    igw.delete(
                        # DryRun=True
                    )
                except boto3.exceptions.Boto3Error as e:
                    print(e)

    def del_sub(self,ec2, vpcid):
        """ Delete the subnets """
        vpc_resource = ec2.Vpc(vpcid)
        subnets = vpc_resource.subnets.all()
        default_subnets = [ec2.Subnet(subnet.id) for subnet in subnets]

        if default_subnets:
            try:
                for sub in default_subnets:
                    sub.delete(
                        # DryRun=True
                    )
            except boto3.exceptions.Boto3Error as e:
                print(e)

    def del_rtb(self,ec2, vpcid):
        """ Delete the route-tables """
        vpc_resource = ec2.Vpc(vpcid)
        rtbs = vpc_resource.route_tables.all()
        if rtbs:
            try:
                for rtb in rtbs:
                    #assoc_attr = [rtb.associations_attribute for rtb in rtbs]
                    if rtb.associations_attribute:
                        if [rtb.associations_attribute[0]['Main'] == True]:
                            continue
                        table = ec2.RouteTable(rtb.id)
                        table.delete(
                            DryRun=False
                        )
                    else:
                        table = ec2.RouteTable(rtb.id)
                        table.delete(
                            DryRun=False
                        )
            except boto3.exceptions.Boto3Error as e:
                print(e)

    def del_acl(self,ec2, vpcid):
        """ Delete the network-access-lists """

        vpc_resource = ec2.Vpc(vpcid)
        acls = vpc_resource.network_acls.all()

        if acls:
            try:
                for acl in acls:
                    if acl.is_default:
                        print(acl.id + " is the default NACL, continue...")
                        continue
                    acl.delete(
                        # DryRun=True
                    )
            except boto3.exceptions.Boto3Error as e:
                print(e)

    def del_sgp(self,ec2, vpcid):
        """ Delete any security-groups """
        vpc_resource = ec2.Vpc(vpcid)
        sgps = vpc_resource.security_groups.all()
        if sgps:
            try:
                for sg in sgps:
                    if sg.group_name == 'default':
                        print(sg.id + " is the default security group, continue...")
                        continue
                    sg.delete(
                        # DryRun=True
                    )
            except boto3.exceptions.Boto3Error as e:
                print(e)

    def del_vpc(self,ec2, vpcid):
        """ Delete the VPC """
        vpc_resource = ec2.Vpc(vpcid)
        try:
            #print("Removing vpc-id: ", vpc_resource.id)
            vpc_resource.delete(
                # DryRun=True
            )
        except boto3.exceptions.Boto3Error as e:
            print(e)
            print("Please remove dependencies and delete VPC manually.")
        # finally:
        #  return status

    def dep_aws_ecv(self):
        try:
            self.del_aws_ecv()
        except:
            pass

        try:
            self.vpc = self.create_vpc(IP_CIDR=self.IP_CIDR,tag=self.tag)

            self.ig = self.create_and_attach_ig(vpc=self.vpc)

            self.route_table = self.create_rtb(vpc=self.vpc, ig=self.ig)

            # Create a Subnet
            self.subnet_mgmt0 = self.create_subnet(CidrBlock=self.CidrBlock_mgmt0, VpcId=self.vpc.id,AvailabilityZone=self.availabilityzone)
            # associate the route table with the subnet
            self.route_table.associate_with_subnet(SubnetId=self.subnet_mgmt0.id)

            subnet_wan0 = self.create_subnet(CidrBlock=self.CidrBlock_wan0, VpcId=self.vpc.id,AvailabilityZone=self.availabilityzone)
            # associate the route table with the subnet
            self.route_table.associate_with_subnet(SubnetId=subnet_wan0.id)

            subnet_lan0 = self.create_subnet(CidrBlock=self.CidrBlock_lan0, VpcId=self.vpc.id,AvailabilityZone=self.availabilityzone)

            # Create a security group
            self.sg_mgmt0 = self.create_security_group(groupname='mgmt0_sg', description='mgmt0', vpcid=self.vpc.id)
            self.sg_wan0 = self.create_security_group(groupname='wan0_sg', description='wan0', vpcid=self.vpc.id)
            self.sg_lan0 = self.create_security_group(groupname='lan0_sg', description='lan0', vpcid=self.vpc.id)

            # Deploy ECV instance
            self.instances = self.create_instances(imageid=self.ami_id, instancetype=self.instancetype,keyname=self.keyname,
            mincount=1,maxcount=1, sg=[self.sg_mgmt0.id],subnet_id= self.subnet_mgmt0.id)

            assert_true(self.instance_status_ok(instance_id=self.instances[0].id))

            self.ec2client1.create_tags(Resources=[self.instances[0].id], Tags=[{'Key': 'Name', 'Value': self.tag}])

            network_interface_wan0 = \
                self.ec2client1.create_network_interface(SubnetId=subnet_wan0.id, Description='EC-V-Wan0',
                                                         Groups=[self.sg_wan0.id])
            network_eni_wan0 = network_interface_wan0['NetworkInterface']['NetworkInterfaceId']
            attach_network_interface = \
            self.ec2client1.attach_network_interface(NetworkInterfaceId=network_eni_wan0, InstanceId=self.instances[0].id,
                                                         DeviceIndex=1)

            self.eip = self.ec2client1.allocate_address(Domain='vpc')

            self.response = self.ec2client1.associate_address(AllocationId=self.eip['AllocationId'],
                                                         NetworkInterfaceId=network_eni_wan0)

            network_interface_lan0 = \
                self.ec2client1.create_network_interface(SubnetId=subnet_lan0.id, Description='EC-V-Lan0',
                                                         Groups=[self.sg_lan0.id])

            network_eni_lan0 = network_interface_lan0['NetworkInterface']['NetworkInterfaceId']
            attach_network_interface = \
            self.ec2client1.attach_network_interface(NetworkInterfaceId=network_eni_lan0,
                                                         InstanceId=self.instances[0].id, DeviceIndex=2)

        except botocore.exceptions.ClientError as error:
            # Put your error handling logic here
            raise error

    def instance_status_ok(self,instance_id):
        """ Return True if EC2 status check are OK"""

        retry_count = 300
        instance_status_check = False
        while retry_count > 0:
            retry_count =  retry_count - 1
            response = self.ec2client1.describe_instance_status(InstanceIds=[instance_id])['InstanceStatuses']
            logger.debug(response)
            for status in response:
                logger.debug(status['InstanceStatus']['Status'])
                if status['InstanceStatus']['Status'] == "ok":
                    instance_status_check = True
                    return True
            if instance_status_check:
                break
            time.sleep(30)
            self.step.genStep("Keep checking status until we get OK")
        return False

    def del_aws_ecv(self):
        try:
            response = self.ec2client1.disassociate_address(AssociationId=self.response['AssociationId'])
            response = self.ec2client1.release_address(AllocationId=self.eip['AllocationId'])
            response = self.ec2client1.stop_instances(InstanceIds= [self.instances[0].id])
        except:
            pass

        try:
            self.terminate_instances(instance_id=([self.instances[0].id]))
        except:
            pass
        try:
            self.del_igw(ec2=self.ec2, vpcid=self.vpc.id)
            self.del_eni(ec2=self.ec2, vpcid=self.vpc.id)
            self.del_sub(ec2=self.ec2, vpcid=self.vpc.id)
            self.del_rtb(ec2=self.ec2, vpcid=self.vpc.id)
            self.del_sgp(ec2=self.ec2, vpcid=self.vpc.id)
            self.del_vpc(ec2=self.ec2, vpcid=self.vpc.id)
        except:
            pass

    def ssh_login(self,hostname, username, **kwargs):
        """ SSH login to resources- but try atleast for a couple minutes."""
        wait = 0
        while wait < 3:
            wait = wait + 1
            try:
                self.step.genStep("Logging into %s as %s: attempt %s" % (hostname, username, wait))
                ssh = paramiko.SSHClient()
                ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
                if 'key_filename' in kwargs:
                    os.system("chmod 400 " + kwargs['key_filename'])
                    ssh.connect(hostname=hostname, username=username, key_filename=kwargs['key_filename'])
                elif 'password' in kwargs:
                    ssh.connect(hostname=hostname, username=username, password=kwargs['password'])
                self.step.genStep('Connected to %s' % hostname)
                return ssh
            except paramiko.AuthenticationException as e:
                raise Exception(e)
            except Exception as e:
                raise Exception(e)
            time.sleep(1)
        return None

    def verifyDeploymentInfo(self,ectag,instanceinfoDetails_expected):
        # instanceinfoDetails_expected = {"ImageId":self.ami_id,'InstanceType':self.instancetype,'KeyName':self.keyname,'Placement':{'AvailabilityZone': 'us-west-1a'},
        #                                  'EnaSupport': True,'SecurityGroups': [{'GroupName': 'mgmt0_sg', 'GroupId': self.sg_mgmt0.id}],
        #                                  'SubnetId':self.subnet_mgmt0.id }

        instanceinfoDetails_actual = {}
        self.step.genStep('Fetch Deployment Info of ECV instance from AWS ')
        ec2 = self.ec2client1.describe_instances(Filters=[{'Name':'tag:Name','Values':[ectag]}])
        for instance in ec2['Reservations']:
            for instanceinfo in instance['Instances']:
                if instanceinfo['State']['Name'] == 'running':
                    instanceinfoDetails_actual = instanceinfo
                    break

        for expected_key in instanceinfoDetails_expected:
            if expected_key in instanceinfoDetails_actual:
                if isinstance(instanceinfoDetails_expected[expected_key], dict):
                    for inner_dict_key in instanceinfoDetails_expected[expected_key]:
                        if inner_dict_key in instanceinfoDetails_actual[expected_key] :
                            assert_equal(instanceinfoDetails_expected[expected_key][inner_dict_key],instanceinfoDetails_actual[expected_key][inner_dict_key])
                        else:
                            assert_false(True,'%s key not present in AWS dict' % inner_dict_key )
                else:
                    assert_equal(instanceinfoDetails_expected[expected_key],instanceinfoDetails_actual[expected_key])

            else:
                assert_false(True,'%s key not present in AWS dict' % expected_key )


    def get_instance_public_ip(self,ectag):
        self.step.genStep('Fetch Deployment Info of ECV instance from AWS to get the Public IP')
        ec2 = self.ec2client1.describe_instances(Filters=[{'Name':'tag:Name','Values':[ectag]}])
        for instance in ec2['Reservations']:
            for instanceinfo in instance['Instances']:
                if instanceinfo['State']['Name'] == 'running':
                    return instanceinfo['PublicIpAddress']

    def changespPortal(self,hostname,username,key_filename):

        vm_ssh_client = self.ssh_login(hostname=hostname, username=username, key_filename=key_filename)
        if not vm_ssh_client:
            error_message = "Unable to establish ssh connection with Applinace IP: %s\n" % hostname
            assert_true(False, error_message)

        chan = vm_ssh_client.invoke_shell()
        chan.send("en\n")
        chan.send("config t\n")
        buf = ""
        pattern = re.compile("ecorg-?.*(config)?#")

        while not pattern.search(buf):
            output = chan.recv(9999).decode("utf-8")
            buf = buf + output
            self.step.genInfo(buf)

        # chan.send("internal set modify - /cn/tunneld/portal/config/host value string portal.example.com\n")
        # buf = ""
        # while not pattern.search(buf):
        #     output = chan.recv(9999).decode("utf-8")
        #     buf = buf + output
        #     self.step.genInfo(buf)

        chan.send("internal set modify - /cn/tunneld/portal/config/registration/key value string RWzaGh9pFuRrAnHOY5zlykOULzBPfgQT\n")
        buf = ""
        while not pattern.search(buf):
            output = chan.recv(9999).decode("utf-8")
            buf = buf + output
            self.step.genInfo(buf)

        chan.send("internal set modify - /cn/tunneld/portal/config/registration/account value string %s\n" %'"Ecorg SQA ZTP Deployment"')
        buf = ""
        while not pattern.search(buf):
            output = chan.recv(9999).decode("utf-8")
            buf = buf + output
            self.step.genInfo(buf)

        chan.send("write mem\n")
        buf = ""
        while not pattern.search(buf):
            output = chan.recv(9999).decode("utf-8")
            buf = buf + output
            self.step.genInfo(buf)
        self.ssh_logout(vm_ssh_client)
        time.sleep(10)

    def ssh_logout(self,ssh_client):
        ssh_client.close()

    def discoverAppliance(self,ip):
        self.step.genStep("Verify appliance %s is discovered." %ip)
        flag = False
        for i in range(10):
            self.step.genInfo("Loop #%s." % (i+1))
            discoveredDevice = getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED)
            deniedDevice = getGmsRestSession(GmsRestURL.APPLIANCE_DENIED)

            for discover in discoveredDevice:
                if (ip in discover['applianceInfo']['publicIp']) and (discover['applianceInfo']['reachabilityStatus']==1) and (discover['applianceInfo']['ip']):
                    flag = True
                    self.apps = discover
                    break
            else:
                self.step.genInfo("Wait for 15 seconds to ensure the appliance is discovered.")
                time.sleep(15)
            if flag == False:
                for denied in deniedDevice:
                    if (ip in denied['applianceInfo']['publicIp']) and (denied['applianceInfo']['reachabilityStatus']==1) and (denied['applianceInfo']['ip']):
                        flag = True
                        self.apps = denied
                        postGmsRestSession("appliance/rediscoverAppliance/%s" % self.apps['id'],{})
                        break
                else:
                    self.step.genInfo("Wait for 15 seconds to ensure the appliance is denied list.")
                    time.sleep(15)
            if flag == True:
                self.step.genInfo("Device Discovered %s" %ip)
                break
        assert_true(flag)

    def approveAppliance(self):
        self.step.genStep("Approve appliance")
        self.approve_id = self.apps['id']
        self.network_id = "1.Network"
        flag = False
        time.sleep(300)
        postGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED_APPROVE_ID % self.approve_id, {'id': '1.Network'})
        time.sleep(400)

        self.approve_app = {"hostName":self.apps['applianceInfo']['hostname'],
                            "serial": self.apps['applianceInfo']['serial'],
                            "networkRole":0,
                            "userName":"admin",
                            "IP":self.apps['applianceInfo']['ip'],
                            "groupId":self.network_id,
                            "latitude":None,
                            "longitude":None,
                            "webProtocolType":3,
                            "softwareVersion":self.apps['applianceInfo']['softwareVersion'],
                            "model":"EC-V",
                            "approve":True}
        for i in range(0,20):
            if flag == False:
                self.step.genStep("Fetch NEPK ID for appliance to which Template is applied")
                self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
                for appliance in self.appliances:
                    if self.apps['applianceInfo']['ip'] in appliance["ip"]:
                        flag = True
                        self.nepks = appliance['id']
                        break
            else:
                break

        postGmsRestSession(GmsRestURL.APPLIANCE_NEPK % self.nepks, self.approve_app)
        postGmsRestSession(GmsRestURL.APPLIANCE_CHANGEGROUP_ID % self.network_id, {"nePks": [self.nepks]})
        postGmsRestSession(GmsRestURL.GMS_APPLIANCEWIZARD_APPLY_ID % self.nepks,{
            "preconfigId": "",
            "wizardData": {
                "applianceExtraInfo": {
                    "location": {
                        "address": "",
                        "address2": "",
                        "city": "",
                        "state": "",
                        "zipCode": "",
                        "country": ""
                    },
                    "contact": {
                        "name": "",
                        "email": ""
                    },
                    "overlaySettings": {
                        "ipsecUdpPort": "12000",
                        "isUserDefinedIPSecUDPPort": False
                    }
                },
                "coordinates": {
                    "latitude": None,
                    "longitude": None
                },
                "overlayRegion": 0,
                "password": {
                    "password": os.environ.get("APPLIANCE_ADMIN_PASSWORD", "<set-appliance-admin-password>")
                },
                "subnets": {
                    "options": {
                        "auto_subnet": {
                            "self": True,
                            "add_local_lan": False,
                            "add_local_wan": False
                        }
                    },
                    "data": {
                        "prefix": {}
                    }
                },
                "overlays": [],
                "templates": [],
                "loopback": {}
            }
        })
        time.sleep(30)
        return self.nepks

    def HttpsLogintoEC2instance(self,publicIP,user='admin',password ='<set-appliance-admin-password>'):
        # url = 'https://' + publicIP + '/rest/json/login'
        # data = json.dumps({"user": user, "password": password})
        # request = urllib2.Request(url, data, {'Content-Type': 'application/json'})
        # response = urllib2.urlopen(request)
        # assert_equal(response.code,200)
        # assert_equal(response.msg, 'OK')
        # cookie = response.info().dict['set-cookie']
        # if 'vxoaSessionID' in cookie:
        #     vxoa_session_id = re.findall(r'(vxoaSessionID=.*?);', cookie)[0]
        #     cookie = vxoa_session_id
        # return cookie
        url = 'https://' + publicIP + '/rest/json/login'
        data = json.dumps({"user": user, "password": password}).encode("utf-8")
        request = urllib.request.Request(url, data, {'Content-Type': 'application/json'})
        response = urllib.request.urlopen(request)
        # cookie = response.info().dict['set-cookie']
        cookie = ""
        for item in response.headers.items():
            if "Set-Cookie" in item:
                cookie = cookie + "," + item[1]
        if 'edgeosCsrfToken' in cookie:
            edgeos_csrf_token = re.findall(r'edgeosCsrfToken=.*?;', cookie)[0]
            vxoa_session_id = re.findall(r'(vxoaSessionID=.*?);', cookie)[0]
            cookie = edgeos_csrf_token + vxoa_session_id
        return cookie


    def download_vm_image(self, image_url=None):
        if image_url is None:
            branch = os.environ['VXOA_BRANCH']
            latest_build = New_appliancehelper.getLatestImageVersion(branch)
            image_url = ("http://" + lab_credentials.get('ip_2170') + "/builds/latest/image-") + latest_build + ".img"
        self.step.genStep("Downloading build image from %s" % image_url)
        image_name = image_url.split("/")[-1]
        self.step.genStep(os.getcwd())
        if os.path.exists(os.getcwd()+'/%s' % image_name):
            self.step.genStep("build image %s already dwonloaded" % image_name)
        else:
            self.step.genStep(os.path.abspath(os.getcwd()))
            os.system("curl %s -o %s" % (image_url, image_name))
            self.step.genInfo("Build image downloaded")

    def upgrade_vm_image(self, vmip=None, image_name=None, wait_time=300, sleep_time=30):
        if image_name is None:
            branch = os.environ['VXOA_BRANCH']
            latest_build = New_appliancehelper.getLatestImageVersion(branch)
            image_url = ("http://" + lab_credentials.get('ip_2170') + "/builds/latest/image-") + latest_build + ".img"
            image_name = image_url.split("/")[-1]
            image_name_path= os.path.abspath(os.getcwd())+"/" + image_name
        self.step.genStep("Upgrading AWS Ecorg VM image to %s" % image_name)
        os.system("chmod 400 " + self.ssh_key_file)
        vm_ip = vmip
        os.system("scp -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no -i %s %s admin@%s:/var/opt/tms/images/" % (self.ssh_key_file, image_name_path, vm_ip))
        app_session = self.connect_vm(vm_ip=vm_ip, user='admin')
        app_session.execute("en")
        app_session.execute("write memory")
        appliance_password = os.environ.get("APPLIANCE_ADMIN_PASSWORD", "<set-appliance-admin-password>")
        resp = app_session.execute(("image install scp://admin:%s@" + lab_credentials.get('ip_2727') + "/var/opt/tms/images/") % appliance_password + image_name)
        self.step.genStep((str(resp)))
        count = 0
        while count < wait_time:
            resp = app_session.execute("show image status")
            self.step.genStep(str(resp))
            if "The image file is not found" in resp or "FAIL:" in resp:
                self.step.genStep("Unable to find image file at url: " + image_name)
                break
            if "Installed the boot image successfully" in resp:
                time.sleep(10)
                self.step.genInfo("Image upgradation successful.")
                self.step.genInfo("Rebooting the appliance.")
                app_session.execute("boot system next")
                app_session.execute("write memory")
                app_session.execute_async('reboot')
                time.sleep(300)
                return True
            else:
                self.step.genInfo("Waiting for the message 'Installed the boot image successfully'")
                time.sleep(sleep_time)
                count = count + sleep_time
        self.step.genStep("Upgrade failed for AWS Ecorg VM image to %s" % image_url)
        return False

    def connect_vm(self, vm_name=None, vm_ip=None, user='admin', ssh_private_key=None):
        self.step.genStep("Verifying AWS Ecorg VM ssh connection")
        if ssh_private_key is None:
            ssh_private_key = self.ssh_key_file
        if vm_ip is None:
            assert vm_name is not None, "vm_name can't be None"
            vm_ip = self.get_vm_public_ip(vm_name=vm_name)
        vm_sess = {'mgmt_addr': vm_ip}
        try:
            app_obj = Appliance(session=vm_sess, user=user, ssh_private_key=ssh_private_key)
            self.step.genInfo("AWS Ecorg VM ssh connection verified.")
            return app_obj
        except:
            self.step.genInfo("Could not connect to Ecorg AWS VM")
            return "Not connected"

    def removeAppliancesFromOrch(self,nepks):
        deleteGmsRestSession(GmsRestURL.APPLIANCE_NEPK % nepks)
        time.sleep(10)

    def create_key_pair(self):
        try:
            response = self.ec2client1.delete_key_pair(KeyName='ec2-key-pair')
        except:
            pass
        if os.path.exists(os.getcwd()+'/testsuites//system//vxoa//aws_ecv_deployement_usecases//ec2-key-pair.pem'):
            os.remove("./testsuites//system//vxoa//aws_ecv_deployement_usecases//ec2-key-pair.pem")

        key_pair = self.ec2client1.create_key_pair(KeyName="ec2-key-pair")

        private_key = key_pair["KeyMaterial"]

        # write private key to file with 400 permissions
        with open(self.ssh_key_file ,"w") as handle:
            handle.write(private_key)
        handle.close()
        os.chmod(self.ssh_key_file, 400)

        # # write private key to file with 400 permissions
        # with open("./testsuites//system//vxoa//aws_ecv_deployement_usecases//aws_ec2_key.pem","w") as handle:
        #     handle.write(private_key)
        # handle.close()
        # os.chmod("./testsuites//system//vxoa//aws_ecv_deployement_usecases//aws_ec2_key.pem", 400)

    def after(self):
        pass

    def tearDown(self):
        try:
            self.after()
            self.del_aws_ecv()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            response = self.ec2client1.delete_key_pair(KeyName='ec2-key-pair')
            os.remove("./testsuites//system//vxoa//aws_ecv_deployement_usecases//ec2-key-pair.pem")
