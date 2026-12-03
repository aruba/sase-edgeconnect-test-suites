from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
import json
import lab_credentials
import os
import New_appliancehelper



class AzuredepecvTemp(FlowsHelpers):
    """
    Template file for azure ecv deployment
    author: srath

    Pre-requisite: Generate ssh-keys(ssh-keygen -t rsa) on slave machine and pass public-key in drive data
    """


    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sub_id = self.drive_data['azure_account'][0]
        self.rgroup = self.drive_data['azure_account'][1]
        self.app_version = self.drive_data['azure_account'][2]
        self.tenant_id = self.drive_data['tenant_id'][0]
        self.client_id = self.drive_data['client_id'][0]
        self.client_secret = self.drive_data['client_secret'][0]
        self.azure_base_network_url = "https://management.azure.com/subscriptions/" + self.sub_id + "/resourceGroups/" + self.rgroup + "/providers/Microsoft.Network/"
        self.azure_base_compute_url = "https://management.azure.com/subscriptions/" + self.sub_id + "/resourceGroups/" + self.rgroup + "/providers/Microsoft.Compute/"
        self.azure_base_id = "/subscriptions/" + self.sub_id + "/resourceGroups/" + self.rgroup + "/providers/Microsoft.Network/"
        self.ssh_pub_key = self.drive_data['ssh_pub_key'][0]
        self.ssh_private_key = self.drive_data['ssh_private_key'][0]
        self.regions = self.drive_data['regions']
        self.vm_types = self.drive_data['vm_types']
        self.images = self.drive_data['images']
        self.subnet_names = self.drive_data['subnet_names']
        self.subnet_addrs = self.drive_data['subnet_addrs']
        path = '/home/jenkins/.ssh/id_rsa.pub'
        read = open(path, 'r')
        azure_key = read.readlines()
        self.az_key = azure_key[0]


    def getAzureToken(self):
        try:
            # authorize with azure
            url = "https://login.windows.net/" + self.tenant_id + "/oauth2/token"
            logger.info("Get token from azure Rest. URL:%s" % (url))
            headers = {'Content-Type': 'application/x-www-form-urlencoded'}
            post_data = "resource=https%3A%2F%2Fmanagement.core.windows.net%2F&client_id=" + self.client_id + "&grant_type=client_credentials&client_secret=" + self.client_secret
            logger.info(post_data)
            req = urllib.request.Request(url, post_data,headers)
            response = urllib.request.urlopen(req)
            if response:
                results = json.loads(response.read())
                logger.info("Token recieved")
                return results["access_token"]
        except:
            logger.info("Unable to fetch token")

    def get_vnet(self, name="EC-East_US"):
        resource = "virtualNetworks/" + name
        url = self.azure_base_network_url + resource + "?api-version=" + self.app_version
        token = self.getAzureToken()
        self.step.genInfo("url:" + url)
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        self.step.genInfo("headers:" + str(headers))
        req = urllib.request.Request(url, headers=headers)
        response = urllib.request.urlopen(req)
        results = json.loads(response.read())
        self.step.genInfo(str(results))

    def create_vnet(self, name=None, region=None, addr_spaces=[(lab_credentials.get('ip_0449') + "/16")], subnet_names=[], subnet_addrs=[]):
        '''
        subnet addrs should be inside the network <redacted-ip>/16 as addr_space is default to that value.
        '''
        self.step.genStep("Creating Virtual Network %s" %name)
        assert name is not None, "name can't be None"
        assert region is not None, "Region can't be None"
        if subnet_names == [] and subnet_addrs == []:
            subnets = [
                      {
                        "name": self.subnet_names[0],
                        "properties": {
                          "addressPrefix": self.subnet_addrs[0]
                        }
                      }
                    ]
        else:
            subnets = []
            for i in range(len(subnet_names)):
                subnets.append({
                        "name": self.subnet_names[i],
                        "properties": {
                          "addressPrefix": self.subnet_addrs[i]
                        }
                      })
        resource = "virtualNetworks/" + name
        url = self.azure_base_network_url + resource + "?api-version=" + self.app_version
        data = {
                  "properties": {
                    "addressSpace": {
                      "addressPrefixes": addr_spaces
                    },
                    "subnets": subnets
                  },
                  "location": region
                }
        data = json.dumps(data)
        token = self.getAzureToken()
        #self.step.genInfo("Token: %s" % str(token))
        self.step.genInfo("Url: " + url)
        self.step.genInfo("Data: " + str(data))
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        self.step.genInfo("Headers: " + str(headers))
        req = urllib.request.Request(url, data, headers)
        req.get_method = lambda: 'PUT'
        response = urllib.request.urlopen(req)
        results = json.loads(response.read())
        self.step.genInfo("Response: " + str(results))
        #assert results['properties']['provisioningState'] == 'Updating', "Vnet provisioning failed"
        assert response.getcode() == 201, "Vnet provisioning failed,"
        time.sleep(60)
        self.step.genInfo("Virtual Network created.")


    def delete_vnet(self, name=None):
        self.step.genStep("Deleting Virtual Network")
        assert name is not None, "name can't be None"
        resource = "virtualNetworks/" + name
        url = self.azure_base_network_url + resource + "?api-version=" + self.app_version
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, headers=headers)
        req.get_method = lambda: 'DELETE'
        response = urllib.request.urlopen(req)
        time.sleep(60)
        self.step.genInfo("Virtual Network deleted.")

    def create_nsg(self, name=None, region=None):
        self.step.genStep("Creating Network Security group")
        assert name is not None, "name can't be None"
        assert region is not None, "Region can't be None"
        resource = "networkSecurityGroups/" + name
        url = self.azure_base_network_url + resource + "?api-version=" + self.app_version
        data = {
                "location": region,
                "properties": {
                        "securityRules": [
                            {
                                "name": "allowssh",
                                "properties": {
                                    "protocol": "*",
                                    "sourceAddressPrefix": "*",
                                    "destinationAddressPrefix": "*",
                                    "access": "Allow",
                                    "destinationPortRange": "22",
                                    "sourcePortRange": "*",
                                    "priority": 100,
                                    "direction": "Inbound"
                                }
                            },
                            {
                                "name": "allowhttps",
                                "properties": {
                                    "protocol": "*",
                                    "sourceAddressPrefix": "*",
                                    "destinationAddressPrefix": "*",
                                    "access": "Allow",
                                    "destinationPortRange": "443",
                                    "sourcePortRange": "*",
                                    "priority": 110,
                                    "direction": "Inbound"
                                }
                            }
                        ]
                    }
            }
        data = json.dumps(data)
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, data, headers=headers)
        req.get_method = lambda: 'PUT'
        response = urllib.request.urlopen(req)
        results = json.loads(response.read())
        self.step.genInfo("Response: " + str(results))
        assert response.getcode() == 201, "NSG provisioning failed"
        #assert results['properties']['provisioningState'] == 'Updating', "NSG provisioning failed"
        time.sleep(60)
        self.step.genInfo("Network Security group created.")

    def delete_nsg(self, name=None):
        self.step.genStep("Deleting Network Security group")
        assert name is not None, "name can't be None"
        resource = "networkSecurityGroups/" + name
        url = self.azure_base_network_url + resource + "?api-version=" + self.app_version
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, headers=headers)
        req.get_method = lambda: 'DELETE'
        response = urllib.request.urlopen(req)
        time.sleep(60)
        self.step.genInfo("Network Security group deleted.")

    def create_public_ip(self, name=None, region=None):
        self.step.genInfo("Creating Public IP")
        assert name is not None, "public_ip_name can't be None"
        assert region is not None, "Region can't be None"
        resource = "publicIPAddresses/" + name
        url = self.azure_base_network_url + resource + "?api-version=" + self.app_version
        data = {
                  "location": region
                }
        data = json.dumps(data)
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, data, headers=headers)
        req.get_method = lambda: 'PUT'
        response = urllib.request.urlopen(req)
        time.sleep(60)
        self.step.genInfo("Public IP created")

    def create_nic(self, name=None, region=None, vnet=None, subnet=None, nsg=None):
        self.step.genStep("Creating Network Interface")
        assert name is not None, "name can't be None"
        assert region is not None, "Region can't be None"
        assert vnet is not None, "vnet can't be None"
        assert nsg is not None, "nsg can't be None"
        public_ip_name = name + "-ip"
        self.create_public_ip(name=public_ip_name, region=region)
        if subnet is None:
            subnet = self.subnet_names[0]
        resource = "networkInterfaces/" + name
        url = self.azure_base_network_url + resource + "?api-version=" + self.app_version
        data = {
                  "properties": {
                    "enableAcceleratedNetworking": True,
                    "ipConfigurations": [
                      {
                        "name": "ipconfig1",
                        "properties": {
                          "publicIPAddress": {
                            "id": self.azure_base_id + "publicIPAddresses/" + public_ip_name
                          },
                          "subnet": {
                            "id": self.azure_base_id + "virtualNetworks/" + vnet + "/subnets/" + subnet
                          }
                        }
                      }
                    ],
                    "networkSecurityGroup": {
                        "id": self.azure_base_id + "networkSecurityGroups/" + nsg
                    },
                  },
                  "location": region
                }
        data = json.dumps(data)
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        self.step.genInfo("Url: " + url)
        self.step.genInfo("Data: " + str(data))
        req = urllib.request.Request(url, data, headers=headers)
        req.get_method = lambda: 'PUT'
        response = urllib.request.urlopen(req)
        results = json.loads(response.read())
        self.step.genInfo("Response: " + str(results))
        assert response.getcode() == 201, "Network Interface provisioning failed"
        #assert results['properties']['provisioningState'] == 'Updating', "Network Interface provisioning failed"
        time.sleep(60)
        self.step.genInfo("Network Interface created.")

    def delete_nic(self, name=None):
        self.step.genStep("Deleting Network Interface")
        assert name is not None, "name can't be None"
        resource = "networkInterfaces/" + name
        url = self.azure_base_network_url + resource + "?api-version=" + self.app_version
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, headers=headers)
        req.get_method = lambda: 'DELETE'
        response = urllib.request.urlopen(req)
        time.sleep(60)
        self.step.genInfo("Network Interface deleted.")

    def create_vm(self, name=None, region=None, vm_type="Standard_DS3_v2", nic=None, nsg=None, vnet=None, subnet=None, image="ecorg-edgeconnect-8-3-0-16", storage_acc_type="StandardSSD_LRS", ssh_pub_key=None):
        self.step.genStep("Creating Ecorg VM")
        assert name is not None, "name can't be None"
        assert region is not None, "Region can't be None"
        assert nic is not None, "nic can't be None"
        assert nsg is not None, "nsg can't be None"
        assert vnet is not None, "vnet can't be None"
        if ssh_pub_key is None:
            ssh_pub_key = self.az_key
        if subnet is None:
            subnet = self.subnet_names[0]
        resource = "virtualMachines/" + name
        url = self.azure_base_compute_url + resource + "?api-version=" + self.app_version
        data = {
                  "location": region,
                  "plan": {
                    "publisher": "ecorg-systems",
                    "product": "silver_peak_edgeconnect",
                    "name": image
                  },
                  "properties": {
                    "hardwareProfile": {
                      "vmSize": vm_type
                    },
                    "storageProfile": {
                      "imageReference": {
                        "sku": image,
                        "publisher": "ecorg-systems",
                        "version": "latest",
                        "offer": "silver_peak_edgeconnect"
                      },
                      "osDisk": {
                        "caching": "ReadWrite",
                        "managedDisk": {
                          "storageAccountType": storage_acc_type
                        },
                        "name": "myVMosdisk",
                        "createOption": "FromImage",
                        "deleteOption": "Delete"
                      }
                    },
                    "osProfile": {
                      "adminUsername": "azureuser",
                      "computerName": name,
                      "linuxConfiguration": {
                        "ssh": {
                          "publicKeys": [
                            {
                              "path": "/home/azureuser/.ssh/authorized_keys",
                              "keyData": ssh_pub_key
                            }
                          ]
                        },
                        "disablePasswordAuthentication": True
                      }
                    },
                    "networkProfile": {
                        "networkApiVersion": self.app_version,
                          "networkInterfaceConfigurations": [
                              {
                                  "name": nic,
                                  "properties": {
                                      "primary": True,
                                      "deleteOption": "Delete",
                                      "ipConfigurations": [
                                          {
                                              "name": "ipconfig1",
                                              "properties": {
                                                  "primary": True,
                                                  "publicIPAddressConfiguration": {
                                                      "name": nic + "-ip",
                                                      "sku": {
                                                          "name": "Standard",
                                                          "tier": "Regional"
                                                      },
                                                      "properties": {
                                                          "deleteOption": "Delete",
                                                          "publicIPAllocationMethod": "Static"
                                                      }
                                                  },
                                                  "subnet": {
                                                      "id": self.azure_base_id + "virtualNetworks/" + vnet + "/subnets/" + subnet
                                                  }
                                              }
                                          }
                                      ],
                                      "networkSecurityGroup": {
                                          "id": self.azure_base_id + "networkSecurityGroups/" + nsg
                                      }
                                  }
                              }
                          ]
                      }
                  }
                }
        data = json.dumps(data)
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        self.step.genInfo("Url: " + url)
        self.step.genInfo("Data: " + str(data))
        req = urllib.request.Request(url, data, headers=headers)
        req.get_method = lambda: 'PUT'
        response = urllib.request.urlopen(req)
        results = json.loads(response.read())
        self.step.genInfo("Response: " + str(results))
        assert response.getcode() == 201, "VM provisioning failed"
        #assert results['properties']['provisioningState'] == 'Creating', "VM provisioning failed"
        time.sleep(300) # Waiting for VM to be provisioned
        self.step.genInfo("VM created.")

    def delete_vm(self, name=None):
        self.step.genStep("Deleting Ecorg VM")
        assert name is not None, "name can't be None"
        resource = "virtualMachines/" + name
        url = self.azure_base_compute_url + resource + "?api-version=" + self.app_version
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, headers=headers)
        req.get_method = lambda: 'DELETE'
        response = urllib.request.urlopen(req)
        time.sleep(180)
        self.step.genInfo("VM deleted.")

    def get_vm_nic(self, vm_name=None):
        self.step.genInfo("Fetching NIC attached to Ecorg VM")
        assert vm_name is not None, "name can't be None"
        resource = "virtualMachines/" + vm_name
        url = self.azure_base_compute_url + resource + "?api-version=" + self.app_version
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, headers=headers)
        response = urllib.request.urlopen(req)
        results = json.loads(response.read())
        vm_nic_id = results['properties']['networkProfile']['networkInterfaces'][0]['id']
        vm_nic = vm_nic_id.split("/")[-1]
        self.step.genInfo(str(vm_nic))
        return vm_nic

    def get_public_ip_name(self, nic_name=None):
        self.step.genInfo("Fetching Public IP name for nic")
        assert nic_name is not None, "name can't be None"
        resource = "networkInterfaces/" + nic_name
        url = self.azure_base_network_url + resource + "?api-version=" + self.app_version
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, headers=headers)
        response = urllib.request.urlopen(req)
        results = json.loads(response.read())
        public_ip_name = results['properties']['ipConfigurations'][0]['properties']['publicIPAddress']['name']
        self.step.genInfo(str(public_ip_name))
        return public_ip_name

    def get_public_ip(self, public_ip_name=None):
        self.step.genInfo("Fetching Public IP for nic")
        assert public_ip_name is not None, "public_ip_name can't be None"
        resource = "publicIPAddresses/" + public_ip_name
        url = self.azure_base_network_url + resource + "?api-version=" + self.app_version
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, headers=headers)
        response = urllib.request.urlopen(req)
        results = json.loads(response.read())
        public_ip = results['properties']['ipAddress']
        self.step.genInfo(str(public_ip))
        return public_ip

    def get_vm_public_ip(self, vm_name=None):
        self.step.genInfo("Fetching Public IP address of Ecorg VM")
        assert vm_name is not None, "vm_name can't be None"
        vm_nic = self.get_vm_nic(vm_name=vm_name)
        public_ip_name = self.get_public_ip_name(nic_name=vm_nic)
        public_ip = self.get_public_ip(public_ip_name=public_ip_name)
        return public_ip

    def connect_vm(self, vm_name=None, vm_ip=None, user='admin', ssh_private_key=None):
        self.step.genStep("Verifying Azure Ecorg VM ssh connection")
        if ssh_private_key is None:
            ssh_private_key = self.ssh_private_key
        if vm_ip is None:
            assert vm_name is not None, "vm_name can't be None"
            vm_ip = self.get_vm_public_ip(vm_name=vm_name)
        vm_sess = {'mgmt_addr': vm_ip}
        try:
            app_obj = Appliance(session=vm_sess, user=user, ssh_private_key=ssh_private_key)
            self.step.genInfo("Azure Ecorg VM ssh connection verified.")
            return app_obj
        except:
            self.step.genInfo("Could not connect to Ecorg Azure VM")
            return "Not connected"

    def download_vm_image(self, image_url=None):
        if image_url is None:
            branch = os.environ['VXOA_BRANCH']
            latest_build = New_appliancehelper.getLatestImageVersion(branch)
            image_url = ("http://" + lab_credentials.get('ip_2170') + "/builds/latest/image-") + latest_build + ".img"
        self.step.genStep("Downloading build image from %s" % image_url)
        image_name = image_url.split("/")[-1]
        print((os.getcwd()))
        print((os.path.abspath(os.getcwd())))
        os.system("curl %s -o %s" % (image_url, image_name))
        self.step.genInfo("Build image downloaded")

    def upgrade_vm_image(self, vm_name=None, image_name=None, wait_time=300, sleep_time=30):
        if image_name is None:
            branch = os.environ['VXOA_BRANCH']
            latest_build = New_appliancehelper.getLatestImageVersion(branch)
            image_url = ("http://" + lab_credentials.get('ip_2170') + "/builds/latest/image-") + latest_build + ".img"
            image_name = image_url.split("/")[-1]
            image_name_path= os.path.abspath(os.getcwd())+"/" + image_name
        self.step.genStep("Upgrading Azure Ecorg VM image to %s" % image_name)
        assert vm_name is not None, "vm_name can't be None"
        vm_ip = self.get_vm_public_ip(vm_name=vm_name)
        os.system("scp -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no -i %s %s admin@%s:/var/opt/tms/images/" % (self.ssh_private_key, image_name_path, vm_ip))
        app_session = self.connect_vm(vm_ip=vm_ip, user='admin')
        app_session.execute("username admin password " + lab_credentials.get('lab_password'))
        app_session.execute("write memory")
        resp = app_session.execute("image install scp://admin:" + lab_credentials.get('lab_password') + ("@" + lab_credentials.get('ip_2727') + "/var/opt/tms/images/") + image_name)
        logger.info(str(resp))
        count = 0
        while count < wait_time:
            resp = app_session.execute("show image status")
            logger.info(str(resp))
            if "The image file is not found" in resp or "FAIL:" in resp:
                logger.info("Unable to find image file at url: " + image_name)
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
        logger.info("Upgrade failed for Azure Ecorg VM image to %s" % image_url)
        return False
