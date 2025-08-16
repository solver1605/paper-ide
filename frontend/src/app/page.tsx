'use client'

import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Search, Upload, Brain, GitBranch } from 'lucide-react'

export default function Home() {
  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <div className="border-b">
        <div className="container mx-auto px-4 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <Brain className="h-8 w-8 text-primary" />
              <h1 className="text-2xl font-bold">Paper IDE</h1>
            </div>
            <div className="flex items-center space-x-4">
              <Button variant="outline">
                <Upload className="mr-2 h-4 w-4" />
                Upload Paper
              </Button>
              <Button>Get Started</Button>
            </div>
          </div>
        </div>
      </div>

      {/* Hero Section */}
      <div className="container mx-auto px-4 py-16">
        <div className="text-center space-y-6 max-w-3xl mx-auto">
          <h2 className="text-4xl font-bold tracking-tight">
            AI-Powered Research with
            <span className="text-primary"> Dependency Trees</span>
          </h2>
          <p className="text-xl text-muted-foreground">
            Explore academic papers through intelligent dependency mapping, 
            AI-powered analysis, and interactive visualization.
          </p>
          
          {/* Search Bar */}
          <div className="relative max-w-lg mx-auto">
            <Search className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
            <Input
              placeholder="Search papers by title, author, or keywords..."
              className="pl-10 h-12"
            />
          </div>
        </div>
      </div>

      {/* Features */}
      <div className="container mx-auto px-4 py-16">
        <h3 className="text-2xl font-bold text-center mb-12">Key Features</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <Card>
            <CardHeader>
              <GitBranch className="h-8 w-8 text-primary mb-2" />
              <CardTitle>Dependency Trees</CardTitle>
              <CardDescription>
                Visualize paper relationships and prerequisites with interactive graphs
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Badge variant="secondary">AI-Powered</Badge>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <Brain className="h-8 w-8 text-primary mb-2" />
              <CardTitle>Smart Analysis</CardTitle>
              <CardDescription>
                Get AI-generated summaries, key insights, and methodology explanations
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Badge variant="secondary">GPT-4</Badge>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <Search className="h-8 w-8 text-primary mb-2" />
              <CardTitle>Reading Order</CardTitle>
              <CardDescription>
                Discover the optimal sequence to understand complex research topics
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Badge variant="secondary">Optimized</Badge>
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Footer */}
      <footer className="border-t mt-16">
        <div className="container mx-auto px-4 py-8">
          <div className="text-center text-muted-foreground">
            <p>© 2024 Paper IDE. AI-powered research made simple.</p>
          </div>
        </div>
      </footer>
    </div>
  );
}
