Information:
Testxx.Yaml file is the input file which contains preconfigurations in xml format.
Testxx.Yaml(ex. Test1.Yaml) will be converted to Base64 encoded string, output.yaml by "def encodeConfigdata(self,tempFile = "Test1Ymal" )" in template file.


Point to remember:
1.
For preconfig to run , package PyYAML -- version 3.11 should be installed.

Command:
apt-get install python-yaml

2.
test_vrf_00_Preconfiguration_SetUp needs to run before executing other test cases.

