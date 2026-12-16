
# Mannequin Driver Parameters


```{csv-table}
:header: Name, Description
:widths: 2, 5
:quote: "'"
:file: MannequinTable.csv
```

## Cervical flexion

The default mannequin accepts `Main.HumanModel.Mannequin.Posture.NeckFlexion`
in degrees; positive values flex the neck. `NeckExtension` remains available
with its existing sign convention: positive values extend the neck. By default,
`NeckFlexion = -NeckExtension`; if both are assigned, an explicit `NeckFlexion`
value controls the driver. The same convention applies to `PostureVel`.
Deprecated custom mannequin files selected with `BM_MANNEQUIN_FILE` continue
to use `NeckExtension`.