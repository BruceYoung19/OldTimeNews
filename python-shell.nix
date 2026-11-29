{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  packages = [
    (pkgs.python3.withPackages (python-pkgs: with python-pkgs; [
      flask
      requests
      pandas
      fontawesomefree
      icalendar
    ]))
  ];

  shellHook = ''
    echo "Python Flask development environment loaded!"
    export FLASK_ENV=development
  '';
}

