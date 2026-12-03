DHCP Relay With Sub-options
------------------------------------
Important Notes:--
1. If we select interface in the Management Services for DHCP Relay which is different from the interface on which the Relay is configured , then we also need to create a new scope for the subnet in
    the windows DHCP server of the selected interface Otherwise no ip will be provided.
2. The above scenario will also not work if sub-option 5 is not selected


HOW TO CREATE NEW SCOPE IN DHCP SERVER ON WINDOWS
--- see TE-1286 a document is attached for more info
