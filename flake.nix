{
  description = "League of Analytics - Development environment";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  };

  outputs =
    { self, nixpkgs, ... }:
    let
      system = "x86_64-linux";
      pkgs = import nixpkgs {
        inherit system;
        config.allowUnfree = true; # required for vscode
      };
    in
    {
      # Used by the `nixfmt` prek hook
      formatter.${system} = nixpkgs.legacyPackages.${system}.nixfmt-tree;

      devShells.${system}.default = pkgs.mkShell {
        packages = with pkgs; [
          # Python tools
          python3
          uv
          ruff

          # Docs
          quarto

          # duckdb dependency
          stdenv.cc.cc.lib

          # Code editor
          vscode

          # Nix linters
          statix
          deadnix

          # Git hooks
          prek
          nodejs
          markdownlint-cli

          # Additional useful tools
          git
          curl
        ];

        # duckdb dependency
        LD_LIBRARY_PATH = "${pkgs.stdenv.cc.cc.lib}/lib";

        shellHook = ''
          alias vscode-web='code serve-web --host 0.0.0.0 --port 8000 --without-connection-token --accept-server-license-terms'

          echo "Development environment ready!"
          echo "Available tools: uv, vscode, pre-commit, git, curl"
          echo "Launch VS Code web UI (LAN, NO PASSWORD):"
          echo "  vscode-web"
        '';
      };

      packages.${system}.default = self.devShells.${system}.default;
    };
}
